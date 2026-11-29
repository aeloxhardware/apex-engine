// Corps du G-code XYZAB en parallele : voir apex/gcode_xyzab.hpp pour le contrat d'equivalence avec
// file_io/gcode_xyzab.py. Chaque fil traite un bloc contigu de mouvements (decoupage, lignes, texte) dans sa propre
// chaine ; seul E avant chaque mouvement (une somme cumulee, O(mouvements)) est calcule avant, en sequence.

#include "apex/gcode_xyzab.hpp"

#include <algorithm>
#include <charconv>
#include <cmath>
#include <limits>
#include <thread>

namespace apex {
namespace {

constexpr int kMaxSplitLevel = 12;               // _MAX_SPLIT_LEVEL de file_io/gcode_xyzab.py
constexpr double kDegToRad = 3.141592653589793 / 180.0;   // np.radians : x * (pi / 180)

struct V3 {
    double x, y, z;
};

// core.geometry_utils.head_directions, meme ordre d'operations : axe le plus interne d'abord, Rodrigues
// d c + (k x d) s + (d . k) k (1 - c).
V3 head_direction(const XyzabParams& p, double a, double b) {
    V3 d{0.0, 0.0, 1.0};
    const double angles[2] = {a, b};
    for (int j = 1; j >= 0; --j) {
        const double* k = p.axes[j];
        const double t = angles[j] * kDegToRad;
        const double c = std::cos(t), s = std::sin(t);
        const V3 cr{k[1] * d.z - k[2] * d.y, k[2] * d.x - k[0] * d.z, k[0] * d.y - k[1] * d.x};
        const double dk = d.x * k[0] + d.y * k[1] + d.z * k[2];
        const double one_c = 1.0 - c;
        d = V3{d.x * c + cr.x * s + dk * k[0] * one_c, d.y * c + cr.y * s + dk * k[1] * one_c,
               d.z * c + cr.z * s + dk * k[2] * one_c};
    }
    return d;
}

double norm3(double x, double y, double z) { return std::sqrt(x * x + y * y + z * z); }

// Ecart de la pointe au milieu du pire morceau, le mouvement etant coupe en `k` morceaux (_pieces).
double worst_deviation(const XyzabParams& p, const double* lo, const double* hi, std::int64_t k) {
    const double da0 = hi[0] - lo[0], da1 = hi[1] - lo[1];
    const double du = 1.0 / static_cast<double>(k);
    double worst = 0.0;
    for (std::int64_t i = 0; i < k; ++i) {
        const double u = static_cast<double>(i) / static_cast<double>(k);
        const V3 d0 = head_direction(p, lo[0] + da0 * u, lo[1] + da1 * u);
        const V3 d1 = head_direction(p, lo[0] + da0 * (u + du), lo[1] + da1 * (u + du));
        const V3 dm = head_direction(p, lo[0] + da0 * (u + 0.5 * du), lo[1] + da1 * (u + 0.5 * du));
        const double dev = p.pivot_to_tip * norm3(0.5 * (d0.x + d1.x) - dm.x, 0.5 * (d0.y + d1.y) - dm.y,
                                                  0.5 * (d0.z + d1.z) - dm.z);
        worst = std::max(worst, dev);
    }
    return worst;
}

std::int64_t piece_count(const XyzabPlan& plan, const XyzabParams& p, std::int64_t mv) {
    if (mv == 0 || p.max_tip_deviation <= 0.0) return 1;
    std::int64_t count = 1;
    for (int level = 0; level < kMaxSplitLevel; ++level) {
        if (!(worst_deviation(p, plan.ang + 2 * (mv - 1), plan.ang + 2 * mv, count) > p.max_tip_deviation)) break;
        count *= 2;
    }
    return count;
}

void put(std::string& out, double v, int decimals) {
    char buf[96];
    const auto res = std::to_chars(buf, buf + sizeof(buf), v, std::chars_format::fixed, decimals);
    out.append(buf, res.ptr);
}

const char* comment_text(std::int32_t c) {
    switch (c) {
        case 1: return " ; approche";
        case 2: return " ; degagement";
        case 3: return " ; degagement final";
        default: return "";
    }
}

struct Row {
    V3 tip, fw;
    double a, b;
};

// Ligne j (1..count) du mouvement mv (_lines) : pointe et angles interpoles depuis la cible precedente, pivot.
Row row_at(const XyzabPlan& plan, const XyzabParams& p, std::int64_t mv, std::int64_t j, std::int64_t count) {
    const std::int64_t s = std::max<std::int64_t>(mv - 1, 0);
    const double u = static_cast<double>(j) / static_cast<double>(count);
    const double* t0 = plan.tip + 3 * s;
    const double* t1 = plan.tip + 3 * mv;
    const double* a0 = plan.ang + 2 * s;
    const double* a1 = plan.ang + 2 * mv;
    Row r;
    r.tip = V3{t0[0] + (t1[0] - t0[0]) * u, t0[1] + (t1[1] - t0[1]) * u, t0[2] + (t1[2] - t0[2]) * u};
    r.a = a0[0] + (a1[0] - a0[0]) * u;
    r.b = a0[1] + (a1[1] - a0[1]) * u;
    const V3 d = head_direction(p, r.a, r.b);
    const double L = p.pivot_to_tip;
    r.fw = V3{r.tip.x + L * d.x, r.tip.y + L * d.y, r.tip.z + L * d.z};
    return r;
}

struct Block {
    std::string text;
    XyzabStats stats;
    bool any = false;
};

void line_break(Block& out) {
    if (out.any) out.text.push_back('\n');
    out.any = true;
}

void note_row(Block& out, const Row& r) {
    XyzabStats& st = out.stats;
    st.tip_z_min = std::min(st.tip_z_min, r.tip.z);
    st.tip_below_plate += r.tip.z < 0.0;
    const double fw[3] = {r.fw.x, r.fw.y, r.fw.z};
    for (int i = 0; i < 3; ++i) {
        st.fw_min[i] = std::min(st.fw_min[i], fw[i]);
        st.fw_max[i] = std::max(st.fw_max[i], fw[i]);
    }
    ++st.rows;
}

struct MoveContext {
    const XyzabPlan& plan;
    const XyzabParams& p;
    const std::vector<double>& before;
    std::string feed_r;
};

void write_move_line(Block& out, const MoveContext& ctx, const Row& r, const Row& prev, std::int64_t mv,
                     double e_cum, bool last) {
    const XyzabParams& p = ctx.p;
    const double tip_d = norm3(r.tip.x - prev.tip.x, r.tip.y - prev.tip.y, r.tip.z - prev.tip.z);
    const double fw_d = norm3(r.fw.x - prev.fw.x, r.fw.y - prev.fw.y, r.fw.z - prev.fw.z);
    double feed = tip_d > 1e-9 ? ctx.plan.speed[mv] * 60.0 * fw_d / std::max(tip_d, 1e-12) : p.rotation_feed;
    feed = std::min(std::max(feed, 1.0), p.max_feed);
    line_break(out);
    std::string& s = out.text;
    s += "G01 X"; put(s, r.fw.x, p.decimals);
    s += " Y"; put(s, r.fw.y, p.decimals);
    s += " Z"; put(s, r.fw.z, p.decimals);
    s += " A"; put(s, r.a, p.decimals);
    s += " B"; put(s, r.b, p.decimals);
    s += " C"; put(s, 0.0, p.decimals);
    if (ctx.plan.printing[mv]) {
        s += " E"; put(s, e_cum, p.decimals);
    }
    s += " F"; put(s, feed, p.decimals);
    if (last) s += comment_text(ctx.plan.comment[mv]);
    note_row(out, r);
}

void write_retraction(Block& out, const MoveContext& ctx, double e) {
    line_break(out);
    out.text += "G01 E";
    put(out.text, e, ctx.p.decimals);
    out.text += " F";
    out.text += ctx.feed_r;
}

void write_move(Block& out, const MoveContext& ctx, std::int64_t mv) {
    const XyzabPlan& plan = ctx.plan;
    const std::int64_t count = piece_count(plan, ctx.p, mv);
    out.stats.subdivided += count > 1;
    if (plan.label[mv] >= 0) {
        line_break(out);
        out.text += ctx.p.labels[static_cast<std::size_t>(plan.label[mv])];
    }
    if (plan.pre[mv]) write_retraction(out, ctx, ctx.before[mv]);
    // ligne precedente : derniere ligne du mouvement precedent (u = 1, independant de son decoupage)
    Row prev = mv == 0 ? row_at(plan, ctx.p, 0, 1, 1) : row_at(plan, ctx.p, mv - 1, 1, 1);
    const double e_piece = plan.e[mv] / static_cast<double>(count);
    double e_cum = 0.0;
    for (std::int64_t j = 1; j <= count; ++j) {
        const Row r = row_at(plan, ctx.p, mv, j, count);
        e_cum = ctx.before[mv] + e_piece * static_cast<double>(j);
        write_move_line(out, ctx, r, prev, mv, e_cum, j == count);
        prev = r;
    }
    if (plan.post[mv]) write_retraction(out, ctx, e_cum + ctx.p.retract_length);
}

// E juste apres la retraction de chaque mouvement (`before` de _lines) : somme cumulee sequentielle, comme np.cumsum.
std::vector<double> e_before(const XyzabPlan& plan, double r) {
    std::vector<double> before(static_cast<std::size_t>(plan.moves));
    double acc = 0.0;
    for (std::int64_t k = 0; k < plan.moves; ++k) {
        const double pre = plan.pre[k] ? -r : 0.0;
        before[static_cast<std::size_t>(k)] = acc + pre;
        acc += pre + plan.e[k] + (plan.post[k] ? r : 0.0);
    }
    return before;
}

void merge(XyzabStats& total, const XyzabStats& part) {
    total.rows += part.rows;
    total.subdivided += part.subdivided;
    total.tip_below_plate += part.tip_below_plate;
    total.tip_z_min = std::min(total.tip_z_min, part.tip_z_min);
    for (int i = 0; i < 3; ++i) {
        total.fw_min[i] = std::min(total.fw_min[i], part.fw_min[i]);
        total.fw_max[i] = std::max(total.fw_max[i], part.fw_max[i]);
    }
}

XyzabStats empty_stats() {
    XyzabStats st;
    const double inf = std::numeric_limits<double>::infinity();
    st.tip_z_min = inf;
    for (int i = 0; i < 3; ++i) {
        st.fw_min[i] = inf;
        st.fw_max[i] = -inf;
    }
    return st;
}

}  // namespace

std::string gcode_xyzab_body(const XyzabPlan& plan, const XyzabParams& params, XyzabStats& stats) {
    const std::vector<double> before = e_before(plan, params.retract_length);
    MoveContext ctx{plan, params, before, {}};
    put(ctx.feed_r, params.retract_speed * 60.0, params.decimals);
    const unsigned hw = std::max(1u, std::thread::hardware_concurrency());
    const std::int64_t want = params.threads > 0 ? params.threads : static_cast<std::int64_t>(hw);
    const std::int64_t blocks = std::max<std::int64_t>(1, std::min<std::int64_t>(want, plan.moves / 4096 + 1));
    std::vector<Block> parts(static_cast<std::size_t>(blocks));
    auto work = [&](std::int64_t b) {
        Block& out = parts[static_cast<std::size_t>(b)];
        out.stats = empty_stats();
        const std::int64_t lo = plan.moves * b / blocks, hi = plan.moves * (b + 1) / blocks;
        for (std::int64_t mv = lo; mv < hi; ++mv) write_move(out, ctx, mv);
    };
    std::vector<std::thread> pool;
    for (std::int64_t b = 1; b < blocks; ++b) pool.emplace_back(work, b);
    work(0);
    for (auto& t : pool) t.join();
    stats = empty_stats();
    std::size_t size = 0;
    for (const Block& part : parts) size += part.text.size() + 1;
    std::string text;
    text.reserve(size);
    for (const Block& part : parts) {
        merge(stats, part.stats);
        if (!part.any) continue;
        if (!text.empty()) text.push_back('\n');
        text += part.text;
    }
    stats.lines = static_cast<std::int64_t>(std::count(text.begin(), text.end(), '\n')) + (text.empty() ? 0 : 1);
    return text;
}

}  // namespace apex
