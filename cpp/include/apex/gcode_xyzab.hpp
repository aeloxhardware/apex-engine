// Corps du G-code de la machine XYZAB (file_io/gcode_xyzab.py, limite #97) : decoupage des mouvements en 2^k
// morceaux, lignes (pivot, avance, E cumule) et texte, en parallele sur les coeurs (demande de l'utilisateur,
// 2026-11-28 : « paralleliser la generation du code G »).
//
// CONTRAT : meme texte que la version Python (`_pieces`, `_lines`, `_text`, `_assemble`), aux memes formules et dans
// le meme ordre d'operations ; nombres formates par std::to_chars (arrondi exact, comme Python). Les fonctions
// trigonometriques de la bibliotheque C et celles de numpy peuvent differer au dernier bit : le test d'equivalence
// (tests/test_gcode_xyzab_native.py) compare donc les lignes mot a mot, les nombres a une unite du dernier chiffre.
// Le plan des mouvements (`_plan`, vectoriel, 0,1 s sur un Benchy) reste cote Python.

#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace apex {

struct XyzabPlan {
    std::int64_t moves = 0;
    const double* tip = nullptr;        // (moves, 3) pointe cible de chaque mouvement
    const double* ang = nullptr;        // (moves, 2) angles A, B (deg)
    const double* e = nullptr;          // (moves,) extrusion du mouvement
    const double* speed = nullptr;      // (moves,) mm/s
    const std::uint8_t* pre = nullptr;  // retraction avant
    const std::uint8_t* post = nullptr; // remise apres
    const std::uint8_t* printing = nullptr;
    const std::int32_t* comment = nullptr;   // 0 aucun, 1 approche, 2 degagement, 3 degagement final
    const std::int32_t* label = nullptr;     // -1 aucun, sinon indice dans `labels` (`;TYPE:` avant le mouvement)
};

struct XyzabParams {
    double axes[2][3] = {{1, 0, 0}, {0, 1, 0}};   // du plus externe (A) au plus interne (B), normes par l'appelant
    double pivot_to_tip = 40.0;
    double max_tip_deviation = 0.0;                // <= 0 : pas de decoupage
    double retract_length = 0.0, retract_speed = 0.0;
    double rotation_feed = 0.0, max_feed = 0.0;
    int decimals = 4;
    int threads = 0;                               // <= 0 : tous les coeurs
    std::vector<std::string> labels;               // etiquettes `;TYPE:...` deja composees
};

struct XyzabStats {
    std::int64_t rows = 0, subdivided = 0, lines = 0, tip_below_plate = 0;
    double tip_z_min = 0.0;
    double fw_min[3] = {0, 0, 0}, fw_max[3] = {0, 0, 0};
};

// Texte des lignes du corps (sans en-tete ni pied), separees par '\n', sans '\n' final.
std::string gcode_xyzab_body(const XyzabPlan& plan, const XyzabParams& params, XyzabStats& stats);

}  // namespace apex
