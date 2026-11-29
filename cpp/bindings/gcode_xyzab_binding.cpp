// Liaison Python du corps du G-code XYZAB : `apex_core.gcode_xyzab_body` (cpp/src/core/gcode_xyzab.cpp).
#include <pybind11/pybind11.h>
#include <pybind11/numpy.h>
#include <pybind11/stl.h>

#include <cstdint>
#include <stdexcept>
#include <string>
#include <vector>

#include "apex/gcode_xyzab.hpp"

namespace py = pybind11;

namespace {

using DoubleArray = py::array_t<double, py::array::c_style | py::array::forcecast>;
using ByteArray = py::array_t<std::uint8_t, py::array::c_style | py::array::forcecast>;
using IntArray = py::array_t<std::int32_t, py::array::c_style | py::array::forcecast>;

void check(bool ok, const char* what) {
    if (!ok) throw std::invalid_argument(std::string("gcode_xyzab_body : ") + what);
}

apex::XyzabParams params_from(const DoubleArray& axes, const py::dict& opt) {
    check(axes.ndim() == 2 && axes.shape(0) == 2 && axes.shape(1) == 3, "axes (2, 3) attendus");
    apex::XyzabParams p;
    for (int j = 0; j < 2; ++j)
        for (int i = 0; i < 3; ++i) p.axes[j][i] = axes.at(j, i);
    p.pivot_to_tip = opt["pivot_to_tip"].cast<double>();
    p.max_tip_deviation = opt["max_tip_deviation"].cast<double>();
    p.retract_length = opt["retract_length"].cast<double>();
    p.retract_speed = opt["retract_speed"].cast<double>();
    p.rotation_feed = opt["rotation_feed"].cast<double>();
    p.max_feed = opt["max_feed"].cast<double>();
    p.decimals = opt["decimals"].cast<int>();
    p.threads = opt["threads"].cast<int>();
    p.labels = opt["labels"].cast<std::vector<std::string>>();
    return p;
}

py::tuple body(const py::dict& plan_in, const DoubleArray& axes, const py::dict& opt) {
    const auto tip = plan_in["tip"].cast<DoubleArray>();
    const auto ang = plan_in["ang"].cast<DoubleArray>();
    const auto e = plan_in["e"].cast<DoubleArray>();
    const auto speed = plan_in["speed"].cast<DoubleArray>();
    const auto pre = plan_in["pre"].cast<ByteArray>();
    const auto post = plan_in["post"].cast<ByteArray>();
    const auto printing = plan_in["printing"].cast<ByteArray>();
    const auto comment = plan_in["comment"].cast<IntArray>();
    const auto label = plan_in["label"].cast<IntArray>();
    const py::ssize_t m = tip.ndim() == 2 ? tip.shape(0) : -1;
    check(m >= 0 && tip.shape(1) == 3 && ang.ndim() == 2 && ang.shape(0) == m && ang.shape(1) == 2, "formes");
    for (py::ssize_t n : {e.size(), speed.size(), pre.size(), post.size(), printing.size(), comment.size(),
                          label.size()})
        check(n == m, "longueurs incoherentes");
    apex::XyzabParams p = params_from(axes, opt);
    for (py::ssize_t k = 0; k < m; ++k)
        check(label.data()[k] < static_cast<std::int32_t>(p.labels.size()), "etiquette hors de la liste");
    apex::XyzabPlan plan{m, tip.data(), ang.data(), e.data(), speed.data(), pre.data(), post.data(),
                         printing.data(), comment.data(), label.data()};
    apex::XyzabStats st;
    std::string text;
    {
        py::gil_scoped_release release;
        text = apex::gcode_xyzab_body(plan, p, st);
    }
    py::dict stats;
    stats["rows"] = st.rows;
    stats["subdivided"] = st.subdivided;
    stats["lines"] = st.lines;
    stats["tip_below_plate"] = st.tip_below_plate;
    stats["tip_z_min"] = st.tip_z_min;
    stats["fw_min"] = py::make_tuple(st.fw_min[0], st.fw_min[1], st.fw_min[2]);
    stats["fw_max"] = py::make_tuple(st.fw_max[0], st.fw_max[1], st.fw_max[2]);
    return py::make_tuple(py::str(text), stats);
}

}  // namespace

void bind_gcode_xyzab(py::module_& m) {
    m.def("gcode_xyzab_body", &body, py::arg("plan"), py::arg("axes"), py::arg("options"),
          "Corps du G-code XYZAB (decoupage, lignes, texte) en parallele : (texte, statistiques).");
}
