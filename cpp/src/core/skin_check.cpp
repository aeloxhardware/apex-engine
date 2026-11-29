// Voir apex/skin_check.hpp.
#include "apex/skin_check.hpp"

#include <algorithm>
#include <cmath>
#include <limits>
#include <thread>

namespace apex {

namespace {

// Segment (a, b) de dense() sans son extremite b : a + (k/m)(b - a), k = 0..m-1.
template <class F>
void segment_points(const double* a, const double* b, double step, F&& emit) {
    const double dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    const double seg = std::sqrt(dx * dx + dy * dy + dz * dz);
    const std::int64_t m = std::max<std::int64_t>(1, static_cast<std::int64_t>(std::ceil(seg / step)));
    for (std::int64_t k = 0; k < m; ++k) {
        const double t = static_cast<double>(k) / static_cast<double>(m);
        emit(a[0] + t * dx, a[1] + t * dy, a[2] + t * dz);
    }
}

// Positionnement de la tete (Rodrigues, rotations en ordre inverse de la liste) d'UN point : la MEME arithmetique,
// terme a terme, que la boucle de check_zone ; le resultat d'un point ne depend que de lui-meme, donc l'appliquer
// point par point (et seulement aux points utiles) donne les memes bits que de le faire pour toute la tete.
inline void rotate_vertex(double* v, const double* axes, std::int64_t n_axes, const double* cosv, const double* sinv) {
    for (std::int64_t ax = n_axes - 1; ax >= 0; --ax) {
        const double kx = axes[ax * 3], ky = axes[ax * 3 + 1], kz = axes[ax * 3 + 2];
        const double c = cosv[ax], sn = sinv[ax];
        const double dot = v[0] * kx + v[1] * ky + v[2] * kz;
        const double cx = ky * v[2] - kz * v[1];
        const double cy = kz * v[0] - kx * v[2];
        const double cz = kx * v[1] - ky * v[0];
        const double nx = v[0] * c + cx * sn + kx * dot * (1.0 - c);
        const double ny = v[1] * c + cy * sn + ky * dot * (1.0 - c);
        const double nz = v[2] * c + cz * sn + kz * dot * (1.0 - c);
        v[0] = nx;
        v[1] = ny;
        v[2] = nz;
    }
}

// Points de la tete regroupes par cellule cubique de cote `side`, chacun avec son centre (centroide) et son rayon
// (distance maximale d'un membre au centre). Une rotation conserve les distances : une fois la tete placee, tous les
// membres restent dans la boule (centre place, rayon).
struct HeadClusters {
    std::vector<double> center;            // K * 3
    std::vector<double> radius;            // K
    std::vector<std::int64_t> begin;       // K + 1 : bornes dans `member`
    std::vector<std::int64_t> member;      // indices des points de la tete, groupe par groupe
};

HeadClusters cluster_head(const double* head, std::int64_t n_head, double side) {
    std::unordered_map<std::int64_t, std::size_t> slot;
    std::vector<std::vector<std::int64_t>> groups;
    const std::int64_t off = std::int64_t(1) << 20;
    for (std::int64_t h = 0; h < n_head; ++h) {
        const auto ci = static_cast<std::int64_t>(std::floor(head[h * 3] / side));
        const auto cj = static_cast<std::int64_t>(std::floor(head[h * 3 + 1] / side));
        const auto ck = static_cast<std::int64_t>(std::floor(head[h * 3 + 2] / side));
        const std::int64_t key = ((ci + off) << 42) | ((cj + off) << 21) | (ck + off);
        const auto [it, fresh] = slot.try_emplace(key, groups.size());
        if (fresh) groups.emplace_back();
        groups[it->second].push_back(h);
    }
    HeadClusters out;
    out.begin.push_back(0);
    for (const auto& g : groups) {
        double cx = 0.0, cy = 0.0, cz = 0.0;
        for (const std::int64_t h : g) { cx += head[h * 3]; cy += head[h * 3 + 1]; cz += head[h * 3 + 2]; }
        const double n = static_cast<double>(g.size());
        cx /= n; cy /= n; cz /= n;
        double r2 = 0.0;
        for (const std::int64_t h : g) {
            const double dx = head[h * 3] - cx, dy = head[h * 3 + 1] - cy, dz = head[h * 3 + 2] - cz;
            r2 = std::max(r2, dx * dx + dy * dy + dz * dz);
            out.member.push_back(h);
        }
        out.center.insert(out.center.end(), {cx, cy, cz});
        out.radius.push_back(std::sqrt(r2));
        out.begin.push_back(static_cast<std::int64_t>(out.member.size()));
    }
    return out;
}

// Marge de securite (mm) des eliminations : tres au-dessus des erreurs d'arrondi (~1e-12 a l'echelle de la piece), tres
// en dessous de tout ecart qui compterait. Une elimination n'a lieu que si TOUS les membres sont hors de portee de
// plus que cette marge ; au moindre doute le groupe est teste point par point, comme avant.
constexpr double kCullGuard = 1e-6;

}  // namespace

SkinCheckIndex::SkinCheckIndex(double cell) : cell_(cell) {}

std::int64_t SkinCheckIndex::cell_key(std::int64_t i, std::int64_t j, std::int64_t k) const {
    // Cles exactes (pas de collision de hachage) : indices de cellule bornes a +-2^20.
    const std::int64_t off = std::int64_t(1) << 20;
    return ((i + off) << 42) | ((j + off) << 21) | (k + off);
}

void SkinCheckIndex::add_point(Layer& layer, double x, double y, double z) const {
    const std::int64_t id = static_cast<std::int64_t>(layer.xyz.size() / 3);
    layer.xyz.push_back(x);
    layer.xyz.push_back(y);
    layer.xyz.push_back(z);
    const auto ci = static_cast<std::int64_t>(std::floor(x / cell_));
    const auto cj = static_cast<std::int64_t>(std::floor(y / cell_));
    const auto ck = static_cast<std::int64_t>(std::floor(z / cell_));
    layer.grid[cell_key(ci, cj, ck)].push_back(id);
}

void SkinCheckIndex::add_polylines(const double* pts, const std::int64_t* starts, std::int64_t n_lines, double step) {
    for (std::int64_t l = 0; l < n_lines; ++l) {
        const std::int64_t s = starts[l], e = starts[l + 1];
        if (e - s < 2) {
            for (std::int64_t i = s; i < e; ++i) add_point(perm_, pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2]);
            continue;
        }
        for (std::int64_t j = s; j + 1 < e; ++j)
            segment_points(pts + j * 3, pts + (j + 1) * 3, step,
                           [&](double x, double y, double z) { add_point(perm_, x, y, z); });
        const double* q = pts + (e - 1) * 3;
        add_point(perm_, q[0], q[1], q[2]);
    }
}

double SkinCheckIndex::nearest(const Layer& layer, double x, double y, double z, double bound) const {
    double best2 = std::numeric_limits<double>::infinity();
    const auto ci = static_cast<std::int64_t>(std::floor(x / cell_));
    const auto cj = static_cast<std::int64_t>(std::floor(y / cell_));
    const auto ck = static_cast<std::int64_t>(std::floor(z / cell_));
    for (std::int64_t di = -1; di <= 1; ++di)
        for (std::int64_t dj = -1; dj <= 1; ++dj)
            for (std::int64_t dk = -1; dk <= 1; ++dk) {
                const auto it = layer.grid.find(cell_key(ci + di, cj + dj, ck + dk));
                if (it == layer.grid.end()) continue;
                for (const std::int64_t id : it->second) {
                    const double dx = x - layer.xyz[id * 3];
                    const double dy = y - layer.xyz[id * 3 + 1];
                    const double dz = z - layer.xyz[id * 3 + 2];
                    const double d2 = dx * dx + dy * dy + dz * dz;
                    if (d2 < best2) best2 = d2;
                }
            }
    const double d = std::sqrt(best2);
    return d < bound ? d : std::numeric_limits<double>::infinity();
}

void SkinCheckIndex::check_zone(const double* head, std::int64_t n_head, const double* axes, std::int64_t n_axes,
                                const double* pts, const std::int64_t* starts, std::int64_t n_lines,
                                const double* cosv, const double* sinv, const std::int64_t* tested,
                                std::int64_t n_tested, double plate_radius, double margin, double reach, double step,
                                std::uint8_t* plate_hit, double* distance) const {
    Layer tmp;
    const double bound = reach + 1.0;
    std::vector<double> verts(static_cast<std::size_t>(n_head * 3));
    std::int64_t t = 0;
    for (std::int64_t l = 0; l < n_lines; ++l) {
        const std::int64_t s = starts[l], e = starts[l + 1];
        std::int64_t seg_done = s;   // segments (j, j+1) deja ajoutes pour j < seg_done
        auto add_segments_upto = [&](std::int64_t j_end) {
            for (; seg_done < j_end; ++seg_done)
                segment_points(pts + seg_done * 3, pts + (seg_done + 1) * 3, step,
                               [&](double x, double y, double z) { add_point(tmp, x, y, z); });
        };
        while (t < n_tested && tested[t] < e) {
            const std::int64_t i = tested[t];
            if (i > s) {
                // dense(p[:i]) = segments s..i-2 entiers + le point p[i-1]
                add_segments_upto(i - 1);
                const double* q = pts + (i - 1) * 3;
                add_point(tmp, q[0], q[1], q[2]);
                // Particularite de la recherche (blocs de 256 points) : quand le point teste
                // est EXACTEMENT un debut de bloc (>= 256), l'arbre du bloc est dense(p[:i+1]) :
                // il contient deja le segment (i-1, i) et p[i]. Reproduit tel quel.
                const std::int64_t local = i - s;
                if (local >= 256 && local % 256 == 0) {
                    add_segments_upto(i);
                    add_point(tmp, pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2]);
                }
            }
            for (std::int64_t h = 0; h < n_head * 3; ++h) verts[h] = head[h];
            for (std::int64_t ax = n_axes - 1; ax >= 0; --ax) {
                const double kx = axes[ax * 3], ky = axes[ax * 3 + 1], kz = axes[ax * 3 + 2];
                const double c = cosv[i * n_axes + ax], sn = sinv[i * n_axes + ax];
                for (std::int64_t h = 0; h < n_head; ++h) {
                    double* v = &verts[h * 3];
                    const double dot = v[0] * kx + v[1] * ky + v[2] * kz;
                    const double cx = ky * v[2] - kz * v[1];
                    const double cy = kz * v[0] - kx * v[2];
                    const double cz = kx * v[1] - ky * v[0];
                    const double nx = v[0] * c + cx * sn + kx * dot * (1.0 - c);
                    const double ny = v[1] * c + cy * sn + ky * dot * (1.0 - c);
                    const double nz = v[2] * c + cz * sn + kz * dot * (1.0 - c);
                    v[0] = nx;
                    v[1] = ny;
                    v[2] = nz;
                }
            }
            const double* p = pts + i * 3;
            bool plate = false;
            double d = std::numeric_limits<double>::infinity();
            for (std::int64_t h = 0; h < n_head; ++h) {
                const double x = verts[h * 3] + p[0], y = verts[h * 3 + 1] + p[1], z = verts[h * 3 + 2] + p[2];
                if (z < margin && std::sqrt(x * x + y * y) < plate_radius + margin) plate = true;
                d = std::min(d, nearest(perm_, x, y, z, bound));
                if (!tmp.xyz.empty()) d = std::min(d, nearest(tmp, x, y, z, bound));
            }
            plate_hit[t] = plate ? 1 : 0;
            distance[t] = d;
            ++t;
        }
        // ligne finie : toute la ligne densifiee rejoint les obstacles de la zone
        if (e - s >= 2) {
            add_segments_upto(e - 1);
            const double* q = pts + (e - 1) * 3;
            add_point(tmp, q[0], q[1], q[2]);
        } else if (e - s == 1) {
            add_point(tmp, pts[s * 3], pts[s * 3 + 1], pts[s * 3 + 2]);
        }
    }
}

void SkinCheckIndex::check_zone_parallel(const double* head, std::int64_t n_head, const double* axes,
                                         std::int64_t n_axes, const double* pts, const std::int64_t* starts,
                                         std::int64_t n_lines, const double* cosv, const double* sinv,
                                         const std::int64_t* tested, std::int64_t n_tested, double plate_radius,
                                         double margin, double reach, double step, std::uint8_t* plate_hit,
                                         double* distance, int threads) const {
    // 1. Couche de la zone dans l'ordre d'insertion final (lignes entieres, segment
    //    par segment, puis le dernier point), et limite de prefixe par point teste.
    Layer zone;
    std::vector<std::int64_t> limit(static_cast<std::size_t>(n_tested), 0);
    std::vector<std::int64_t> seg_first;
    std::int64_t t = 0;
    for (std::int64_t l = 0; l < n_lines; ++l) {
        const std::int64_t s = starts[l], e = starts[l + 1];
        const std::int64_t line_start = static_cast<std::int64_t>(zone.xyz.size() / 3);
        seg_first.assign(static_cast<std::size_t>(std::max<std::int64_t>(e - s, 0)), 0);
        if (e - s >= 2) {
            for (std::int64_t j = s; j + 1 < e; ++j) {
                seg_first[j - s] = static_cast<std::int64_t>(zone.xyz.size() / 3);
                segment_points(pts + j * 3, pts + (j + 1) * 3, step,
                               [&](double x, double y, double z) { add_point(zone, x, y, z); });
            }
            seg_first[e - 1 - s] = static_cast<std::int64_t>(zone.xyz.size() / 3);   // dernier point
            const double* q = pts + (e - 1) * 3;
            add_point(zone, q[0], q[1], q[2]);
        } else if (e - s == 1) {
            seg_first[0] = static_cast<std::int64_t>(zone.xyz.size() / 3);
            add_point(zone, pts[s * 3], pts[s * 3 + 1], pts[s * 3 + 2]);
        }
        while (t < n_tested && tested[t] < e) {
            const std::int64_t i = tested[t];
            if (i <= s) {
                limit[t] = line_start;                          // lignes precedentes seulement
            } else {
                const std::int64_t local = i - s;
                // dense(p[:i]) : segments s..i-2 + p[i-1] (premier point du segment i-1) ;
                // blocs de 256 : + segment i-1 + p[i] (premier point du segment i, ou le dernier point).
                const std::int64_t last = (local >= 256 && local % 256 == 0) ? i : i - 1;
                limit[t] = seg_first[last - s] + 1;
            }
            ++t;
        }
    }
    // 2. Points testes, independants : repartis sur les fils.
    const double bound = reach + 1.0;
    auto nearest_prefix = [&](double x, double y, double z, std::int64_t lim) {
        double best2 = std::numeric_limits<double>::infinity();
        if (lim <= 0) return std::numeric_limits<double>::infinity();
        const auto ci = static_cast<std::int64_t>(std::floor(x / cell_));
        const auto cj = static_cast<std::int64_t>(std::floor(y / cell_));
        const auto ck = static_cast<std::int64_t>(std::floor(z / cell_));
        for (std::int64_t di = -1; di <= 1; ++di)
            for (std::int64_t dj = -1; dj <= 1; ++dj)
                for (std::int64_t dk = -1; dk <= 1; ++dk) {
                    const auto it = zone.grid.find(cell_key(ci + di, cj + dj, ck + dk));
                    if (it == zone.grid.end()) continue;
                    for (const std::int64_t id : it->second) {
                        if (id >= lim) break;                   // rangs croissants dans chaque cellule
                        const double dx = x - zone.xyz[id * 3];
                        const double dy = y - zone.xyz[id * 3 + 1];
                        const double dz = z - zone.xyz[id * 3 + 2];
                        const double d2 = dx * dx + dy * dy + dz * dz;
                        if (d2 < best2) best2 = d2;
                    }
                }
        const double d = std::sqrt(best2);
        return d < bound ? d : std::numeric_limits<double>::infinity();
    };
    // Un groupe de points de la tete n'est teste point par point que si son contact est POSSIBLE : plateau (hauteur
    // et rayon, avec le rayon du groupe) et obstacle (une cellule non vide de la grille a portee `bound + rayon`).
    // Sinon tous ses membres auraient rendu "pas de plateau" et "distance infinie" : on les saute, sans changer un
    // bit du resultat. La plupart des points de la tete (le corps, loin de la piece) tombent dans ce cas.
    const HeadClusters clusters = cluster_head(head, n_head, cell_);
    const std::size_t n_clusters = clusters.radius.size();
    auto obstacle_near = [&](const double* q, double reach_t, std::int64_t lim) {
        const auto lo_i = static_cast<std::int64_t>(std::floor((q[0] - reach_t) / cell_));
        const auto hi_i = static_cast<std::int64_t>(std::floor((q[0] + reach_t) / cell_));
        const auto lo_j = static_cast<std::int64_t>(std::floor((q[1] - reach_t) / cell_));
        const auto hi_j = static_cast<std::int64_t>(std::floor((q[1] + reach_t) / cell_));
        const auto lo_k = static_cast<std::int64_t>(std::floor((q[2] - reach_t) / cell_));
        const auto hi_k = static_cast<std::int64_t>(std::floor((q[2] + reach_t) / cell_));
        for (std::int64_t i = lo_i; i <= hi_i; ++i)
            for (std::int64_t j = lo_j; j <= hi_j; ++j)
                for (std::int64_t k = lo_k; k <= hi_k; ++k) {
                    const std::int64_t key = cell_key(i, j, k);
                    if (perm_.grid.find(key) != perm_.grid.end()) return true;
                    const auto zt = zone.grid.find(key);
                    if (zt != zone.grid.end() && lim > 0 && zt->second.front() < lim) return true;   // rangs croissants
                }
        return false;
    };
    auto work = [&](std::int64_t begin, std::int64_t end) {
        for (std::int64_t tt = begin; tt < end; ++tt) {
            const std::int64_t i = tested[tt];
            const double* p = pts + i * 3;
            const double* cos_row = cosv + i * n_axes;
            const double* sin_row = sinv + i * n_axes;
            bool plate = false;
            double d = std::numeric_limits<double>::infinity();
            for (std::size_t k = 0; k < n_clusters; ++k) {
                double q[3] = {clusters.center[k * 3], clusters.center[k * 3 + 1], clusters.center[k * 3 + 2]};
                rotate_vertex(q, axes, n_axes, cos_row, sin_row);
                q[0] += p[0]; q[1] += p[1]; q[2] += p[2];
                const double r = clusters.radius[k];
                const bool plate_possible = !plate
                    && !(q[2] - r - kCullGuard >= margin
                         || std::sqrt(q[0] * q[0] + q[1] * q[1]) - r - kCullGuard >= plate_radius + margin);
                const bool near_obstacle = obstacle_near(q, bound + r + kCullGuard, limit[tt]);
                if (!plate_possible && !near_obstacle) continue;
                for (std::int64_t m = clusters.begin[k]; m < clusters.begin[k + 1]; ++m) {
                    const std::int64_t h = clusters.member[static_cast<std::size_t>(m)];
                    double v[3] = {head[h * 3], head[h * 3 + 1], head[h * 3 + 2]};
                    rotate_vertex(v, axes, n_axes, cos_row, sin_row);
                    const double x = v[0] + p[0], y = v[1] + p[1], z = v[2] + p[2];
                    if (plate_possible && z < margin && std::sqrt(x * x + y * y) < plate_radius + margin) plate = true;
                    if (near_obstacle) {
                        d = std::min(d, nearest(perm_, x, y, z, bound));
                        d = std::min(d, nearest_prefix(x, y, z, limit[tt]));
                    }
                }
            }
            plate_hit[tt] = plate ? 1 : 0;
            distance[tt] = d;
        }
    };
    unsigned count = threads > 0 ? static_cast<unsigned>(threads) : std::max(1u, std::thread::hardware_concurrency());
    count = static_cast<unsigned>(std::min<std::int64_t>(count, std::max<std::int64_t>(1, n_tested / 8)));
    if (count <= 1) {
        work(0, n_tested);
        return;
    }
    std::vector<std::thread> pool;
    const std::int64_t chunk = (n_tested + count - 1) / count;
    for (unsigned k = 0; k < count; ++k) {
        const std::int64_t b = k * chunk, e = std::min(n_tested, b + chunk);
        if (b >= e) break;
        pool.emplace_back(work, b, e);
    }
    for (auto& th : pool) th.join();
}

}  // namespace apex
