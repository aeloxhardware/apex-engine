// GENERE par scripts/gen_params.py depuis les dataclasses Python. NE PAS EDITER.
// Contrat de parametres du moteur (meme contenu que config/params.schema.json).
// Les champs Python `typing.Any` (ex. MachineProfile.nozzle_model) sont
// volontairement absents : donnees d'execution, pas parametres.
#pragma once

#include <array>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace apex::params {

enum class InfillPattern { LINES, GRID, CROSSED_ZIGZAG, OSCILLATING_SPIRAL };
inline const char* to_string(InfillPattern v) {
    switch (v) {
        case InfillPattern::LINES: return "lines";
        case InfillPattern::GRID: return "grid";
        case InfillPattern::CROSSED_ZIGZAG: return "crossed_zigzag";
        case InfillPattern::OSCILLATING_SPIRAL: return "oscillating_spiral";
    }
    return "";
}

struct OverhangParams {
    double overhang_angle_threshold_deg{45.0};
    int bridge_detection_ray_density{4};
    double bridge_support_ratio_threshold{0.7};
    double bridge_max_gap_distance{2.0};
    double bridge_horizontal_angle_tolerance_deg{10.0};
    std::vector<double> up_vector{std::vector<double>{0.0, 0.0, 1.0}};
};

struct RotationAxisSpec {
    std::vector<double> axis{};
    std::array<double, 2> angle_range_deg{};
};

struct SegmentationParams {
    int direction_candidate_count{26};
    double max_angle_from_direction_deg{45.0};
    std::optional<double> max_region_merge_angle_deg{std::nullopt};
    std::optional<double> platform_z{std::nullopt};
    double platform_contact_tolerance{0.5};
    std::optional<std::vector<RotationAxisSpec>> rotation_axes{std::nullopt};
    std::vector<double> up_vector{std::vector<double>{0.0, 0.0, 1.0}};
};

struct ConformParams {
    double depth{10.0};
    double tilt_min_deg{2.0};
    double tilt_max_deg{45.0};
    double min_width{5.0};
    double ratio{0.5};
    double surface_reach{0.75};
    double sample_spacing{0.4};
    double ceiling_tilt_deg{135.0};
    double flat_min_width{1.0};
    double flush_tolerance{0.25};
};

struct PlanarParams {
    double overhang_deg{60.0};
    double ceiling_deg{80.0};
    double lip{1.5};
    double slope_reach{2.0};
    double bridge_span{25.0};
    double min_patch_area{4.0};
    double core{2.0};
    double ramp{8.0};
    double flat_height{0.6};
    int smooth_iterations{20};
    double lean_deg{30.0};
    std::optional<ConformParams> conform{ConformParams{.depth = 10.0, .tilt_min_deg = 2.0, .tilt_max_deg = 45.0, .min_width = 5.0, .ratio = 0.5, .surface_reach = 0.75, .sample_spacing = 0.4, .ceiling_tilt_deg = 135.0, .flat_min_width = 1.0, .flush_tolerance = 0.25}};
    double top_depth{0.0};
    double top_ramp{2.0};
    double top_angle_deg{45.0};
};

struct FieldSolverParams {
    double resolution{1.5};
    int max_solver_iterations{2000};
    double convergence_tolerance{1e-08};
    int direct_solve_node_threshold{30000};
    bool use_ilu_preconditioner{false};
    double platform_anchor_weight{1000000.0};
    std::optional<std::vector<double>> up_vector{std::vector<double>{0.0, 0.0, 1.0}};
    double heat_method_time_factor{100.0};
    std::optional<std::vector<double>> radial_tilt_origin{std::nullopt};
    bool heat_project_reachable{true};
    std::optional<PlanarParams> planar{std::nullopt};
};

struct LayerParams {
    double layer_height_base{0.2};
    double weld_tolerance_factor{1e-06};
    std::optional<double> split_disjoint_clusters{std::nullopt};
    bool isovalue_order{true};
    bool align_levels{true};
};

struct Step6Params {
    bool native_fill{true};
    bool native_layer{true};
    double nozzle_width{0.4};
    int wall_count{2};
    double infill_density{0.2};
    InfillPattern infill_pattern{InfillPattern::CROSSED_ZIGZAG};
    double bridge_contour_ratio_threshold{0.05};
    int bridge_anchor_extra_walls{2};
    double degenerate_area_ratio{1e-06};
    std::optional<double> out_of_plane_interpolation_power{std::nullopt};
    bool split_rings_into_runs{false};
    bool split_open_polylines{false};
    bool continuous_rings{false};
    double run_split_min_amplitude{1e-12};
    double run_split_min_slope_deg{0.0};
    int solid_top_layers{0};
    int solid_bottom_layers{0};
    double min_fill_length{0.0};
    double solid_line_resample{0.0};
    std::optional<std::array<double, 3>> spiral_axis_origin{std::nullopt};
    std::optional<double> spiral_alternation_threshold{std::nullopt};
    std::optional<double> spiral_peak_spacing{std::nullopt};
    double spiral_randomization_threshold{0.5};
    int spiral_seed{0};
    bool on_layer{false};
};

struct HoleCostModel {
    double reheat_penalty{1.0};
    double adhesion_risk_weight{1.0};
};

struct PurgeCostModel {
    double volume_per_purge{1.0};
    double time_per_purge{1.0};
};

struct Step7Params {
    double surface_color_distance{0.5};
    HoleCostModel hole_cost_model{HoleCostModel{.reheat_penalty = 1.0, .adhesion_risk_weight = 1.0}};
    PurgeCostModel purge_cost_model{PurgeCostModel{.volume_per_purge = 1.0, .time_per_purge = 1.0}};
    int max_open_holes{4};
    int escape_direction_count{16};
    std::optional<std::vector<RotationAxisSpec>> rotation_axes{std::nullopt};
    int deadline_ray_samples{24};
};

struct ColorMap {
    std::map<int, int> per_face_color{};
    double merge_tolerance{};
};

struct Step8Params {
    bool native_grid_fallback{true};
    int ik_samples_per_axis{10};
    int ik_refine_iterations{8};
    double ik_refine_step_multiplier{0.5};
    double singularity_radius_epsilon{0.001};
    double travel_feedrate{0.0};
    double default_feedrate{1000.0};
    double max_unreachable_angular_error_deg{5.0};
    bool clamp_angle_rates{false};
    int free_axis_median_window{9};
    bool per_point_normal{true};
    bool per_point_normal_nodal{false};
};

struct CollisionSimParams {
    double path_sampling_step{};
    double safety_margin{};
    std::optional<double> printed_part_margin{};
    int max_adjustment_iterations{};
    double grid_cell_size_multiplier{};
    double toolhead_sample_spacing{};
    double nozzle_contact_clearance{};
    bool fast_kdtree{};
    double fast_densify_step{};
};

struct Step10Params {
    int max_adjustment_iterations{3};
    int reorientation_samples_per_axis{12};
    double max_direction_deviation_deg{45.0};
    double excluded_range_half_width_deg{15.0};
    int rate_limit_neighbor_margin{1};
    std::optional<double> orientation_support_min_residual_deg{std::nullopt};
};

struct AABB {
    std::vector<double> min_corner{};
    std::vector<double> max_corner{};
};

struct MachineProfile {
    std::vector<RotationAxisSpec> rotation_axes{std::vector<RotationAxisSpec>{}};
    std::vector<double> platform_origin{};
    // nozzle_model : donnee d'execution, non transcrite
    std::string toolhead_id{""};
    double nozzle_diameter{0.4};
    double max_angular_velocity{0.0};
    double max_angular_acceleration{0.0};
    std::optional<AABB> build_volume{std::nullopt};
    double z_clearance_min{0.0};
    std::optional<double> platform_radius{std::nullopt};
    std::optional<double> platform_thickness{std::nullopt};
    std::vector<int> position_coupled_axes{std::vector<int>{}};
    std::optional<std::vector<double>> radial_direction{std::nullopt};
    std::string kinematics{"polar"};
    std::optional<std::vector<double>> platform_size{std::nullopt};
    std::optional<double> pivot_to_tip{std::nullopt};
    std::optional<std::map<int, int>> toolhead_envelope{std::nullopt};
};

struct TravelRoutingParams {
    double length_threshold{5.0};
    double lift_height{3.0};
    double max_lift_multiplier{4.0};
    int traverse_samples{1};
    double routing_toolhead_sample_spacing{15.0};
    double routing_grid_cell_size_multiplier{40.0};
};

struct CollisionOrderParams {
    double pose_spacing{3.0};
    double material_spacing{1.5};
    double head_sample_spacing{6.0};
    double margin{1.0};
    double nozzle_contact_clearance{3.0};
    int neighbours{4};
    std::optional<double> support_depth{0.3};
    double support_radius{0.6};
};

struct SupportCheckParams {
    double horizontal_search_radius_factor{2.5};
    double vertical_search_height_factor{7.5};
    double platform_contact_tolerance_factor{2.5};
    double path_sampling_step{0.0};
    bool locate_supporting_point{false};
    double grid_cell_size_multiplier{1.0};
    int direction_candidate_count{26};
    bool tool_axis_check{true};
    bool previous_layers_only{true};
};

struct SkinParams {
    double thickness{0.2};
    std::string pattern{"auto"};
    double head_tolerance_deg{45.0};
    double trim_radius{2.0};
    int max_iter{8};
    double loop_sampling{2.0};
    int exclusion_rounds{3};
    std::optional<double> plate_radius{std::nullopt};
    std::optional<int> face_sample{std::nullopt};
    double head_sample_spacing{5.0};
    std::optional<int> workers{std::nullopt};
    std::optional<double> stair_min_deg{2.0};
    std::optional<double> stair_max_deg{80.0};
    bool proxy_loop{true};
    bool latest_band{true};
    bool body_margin{true};
    double island_area{15.0};
    double conform_clearance{1.5};
    std::optional<double> contact_deg{60.0};
};

struct ReliefParams {
    double angle_deg{45.0};
    std::optional<double> reach{std::nullopt};
    double cell{0.25};
    double vertical_tilt_deg{20.0};
    double min_thickness{0.1};
    double flat_depth{2.0};
    double flat_ramp{1.0};
};

struct SkinProjectionParams {
    double chord_tolerance{0.02};
    int max_rounds{3};
    double max_shift{1.5};
    double crease_angle_deg{8.0};
    double crease_tolerance{0.0001};
    int batch{200000};
    bool in_layer{true};
};

struct SurfaceLevelParams {
    double subdivide{1.0};
    double match_tol{0.5};
    double loose_match_tol{1.0};
    double ambiguity_ratio{2.5};
    double far_match_tol{3.0};
    double far_ratio{5.0};
    double tangent_gradient{0.17};
    double rival_tangent_fraction{0.3};
    double sample_step{0.05};
    double simplify_tol{0.01};
    double max_segment{0.3};
    double curved_tol{0.05};
    double close_tol{0.001};
    int neighbours{8};
    bool complete{true};
    double cover_tol{0.4};
    double uncovered_fraction{0.95};
    double fragment_fraction{0.5};
    double min_added_length{2.0};
    double added_flatness{0.05};
    double added_tangent_fraction{0.02};
    double added_max_width{2.0};
    double added_min_width{0.4};
};

struct PlanarSectionParams {
    double angle_tol_deg{0.5};
    double flat_tol{0.05};
    double match_tol{0.5};
    double loose_match_tol{1.0};
    double ambiguity_ratio{2.5};
    double close_tol{0.001};
    double sample_step{0.05};
    double simplify_tol{0.01};
    double neighbourhood{2.0};
    std::optional<SurfaceLevelParams> surface_levels{SurfaceLevelParams{.subdivide = 1.0, .match_tol = 0.5, .loose_match_tol = 1.0, .ambiguity_ratio = 2.5, .far_match_tol = 3.0, .far_ratio = 5.0, .tangent_gradient = 0.17, .rival_tangent_fraction = 0.3, .sample_step = 0.05, .simplify_tol = 0.01, .max_segment = 0.3, .curved_tol = 0.05, .close_tol = 0.001, .neighbours = 8, .complete = true, .cover_tol = 0.4, .uncovered_fraction = 0.95, .fragment_fraction = 0.5, .min_added_length = 2.0, .added_flatness = 0.05, .added_tangent_fraction = 0.02, .added_max_width = 2.0, .added_min_width = 0.4}};
};

struct RuntimeOptions {
    bool native{false};
    bool gpu{false};
    std::string grid_mode{"stamped"};
    bool tetgen_worker{true};
    std::optional<std::string> tetgen_log{std::nullopt};
    bool speculative_tetgen{true};
    std::optional<int> step6_threads{std::nullopt};
    std::optional<int> gcode_workers{std::nullopt};
};

struct PipelineParams {
    double resolution{1.5};
    bool allow_multi_mesh{true};
    std::optional<double> near_platform_resolution{0.5};
    double near_platform_margin{5.0};
    std::optional<double> junction_refinement_resolution{std::nullopt};
    double junction_refinement_angle_deg{30.0};
    double junction_refinement_margin{3.0};
    bool place_on_platform{true};
    std::string mesher{"tetgen"};
    double tetranet_refuse_ratio{0.05};
    double tetranet_feature_angle_deg{0.0};
    OverhangParams overhang{OverhangParams{.overhang_angle_threshold_deg = 45.0, .bridge_detection_ray_density = 4, .bridge_support_ratio_threshold = 0.7, .bridge_max_gap_distance = 2.0, .bridge_horizontal_angle_tolerance_deg = 10.0, .up_vector = std::vector<double>{0.0, 0.0, 1.0}}};
    SegmentationParams segmentation{SegmentationParams{.direction_candidate_count = 26, .max_angle_from_direction_deg = 45.0, .max_region_merge_angle_deg = std::nullopt, .platform_z = std::nullopt, .platform_contact_tolerance = 0.5, .rotation_axes = std::nullopt, .up_vector = std::vector<double>{0.0, 0.0, 1.0}}};
    FieldSolverParams field_solver{FieldSolverParams{.resolution = 1.5, .max_solver_iterations = 2000, .convergence_tolerance = 1e-08, .direct_solve_node_threshold = 30000, .use_ilu_preconditioner = false, .platform_anchor_weight = 1000000.0, .up_vector = std::vector<double>{0.0, 0.0, 1.0}, .heat_method_time_factor = 100.0, .radial_tilt_origin = std::nullopt, .heat_project_reachable = true, .planar = PlanarParams{.overhang_deg = 60.0, .ceiling_deg = 80.0, .lip = 1.5, .slope_reach = 2.0, .bridge_span = 25.0, .min_patch_area = 4.0, .core = 2.0, .ramp = 8.0, .flat_height = 0.6, .smooth_iterations = 20, .lean_deg = 30.0, .conform = ConformParams{.depth = 10.0, .tilt_min_deg = 2.0, .tilt_max_deg = 45.0, .min_width = 5.0, .ratio = 0.5, .surface_reach = 0.75, .sample_spacing = 0.4, .ceiling_tilt_deg = 135.0, .flat_min_width = 1.0, .flush_tolerance = 0.25}, .top_depth = 0.0, .top_ramp = 2.0, .top_angle_deg = 45.0}}};
    LayerParams layers{LayerParams{.layer_height_base = 0.2, .weld_tolerance_factor = 1e-06, .split_disjoint_clusters = std::nullopt, .isovalue_order = true, .align_levels = true}};
    Step6Params toolpath2d{Step6Params{.native_fill = true, .native_layer = true, .nozzle_width = 0.4, .wall_count = 2, .infill_density = 0.2, .infill_pattern = InfillPattern::CROSSED_ZIGZAG, .bridge_contour_ratio_threshold = 0.05, .bridge_anchor_extra_walls = 2, .degenerate_area_ratio = 1e-06, .out_of_plane_interpolation_power = 2.0, .split_rings_into_runs = true, .split_open_polylines = false, .continuous_rings = true, .run_split_min_amplitude = 0.05, .run_split_min_slope_deg = 20.0, .solid_top_layers = 4, .solid_bottom_layers = 3, .min_fill_length = 0.8, .solid_line_resample = 1.0, .spiral_axis_origin = std::nullopt, .spiral_alternation_threshold = std::nullopt, .spiral_peak_spacing = std::nullopt, .spiral_randomization_threshold = 0.5, .spiral_seed = 0, .on_layer = false}};
    Step7Params scheduling{Step7Params{.surface_color_distance = 0.5, .hole_cost_model = HoleCostModel{.reheat_penalty = 1.0, .adhesion_risk_weight = 1.0}, .purge_cost_model = PurgeCostModel{.volume_per_purge = 1.0, .time_per_purge = 1.0}, .max_open_holes = 4, .escape_direction_count = 16, .rotation_axes = std::nullopt, .deadline_ray_samples = 24}};
    std::optional<ColorMap> color_map{std::nullopt};
    Step8Params machine_toolpath{Step8Params{.native_grid_fallback = true, .ik_samples_per_axis = 10, .ik_refine_iterations = 8, .ik_refine_step_multiplier = 0.5, .singularity_radius_epsilon = 0.001, .travel_feedrate = 0.0, .default_feedrate = 1000.0, .max_unreachable_angular_error_deg = 5.0, .clamp_angle_rates = false, .free_axis_median_window = 9, .per_point_normal = true, .per_point_normal_nodal = false}};
    CollisionSimParams collision{CollisionSimParams{.path_sampling_step = 2.0, .safety_margin = 1.0, .printed_part_margin = -0.15, .max_adjustment_iterations = 3, .grid_cell_size_multiplier = 4.0, .toolhead_sample_spacing = 5.0, .nozzle_contact_clearance = 3.0, .fast_kdtree = true, .fast_densify_step = 0.25}};
    Step10Params adjustment{Step10Params{.max_adjustment_iterations = 3, .reorientation_samples_per_axis = 12, .max_direction_deviation_deg = 45.0, .excluded_range_half_width_deg = 15.0, .rate_limit_neighbor_margin = 1, .orientation_support_min_residual_deg = std::nullopt}};
    bool height_clamp{true};
    std::optional<std::vector<double>> coupled_reorientation_tiers{std::nullopt};
    int coupled_reorientation_rounds{3};
    MachineProfile machine_profile{MachineProfile{.rotation_axes = std::vector<RotationAxisSpec>{RotationAxisSpec{.axis = std::vector<double>{0.0, 0.0, 1.0}, .angle_range_deg = std::array<double, 2>{0.0, 360.0}}, RotationAxisSpec{.axis = std::vector<double>{1.0, 0.0, 0.0}, .angle_range_deg = std::array<double, 2>{0.0, 185.0}}}, .platform_origin = std::vector<double>{0.0, 0.0, 0.0}, .toolhead_id = "aetheris-4", .nozzle_diameter = 0.4, .max_angular_velocity = 29.08940264298949, .max_angular_acceleration = 22.689280275926283, .build_volume = std::nullopt, .z_clearance_min = 0.0, .platform_radius = 150.0, .platform_thickness = 1.0, .position_coupled_axes = std::vector<int>{0}, .radial_direction = std::vector<double>{0.0, -1.0, 0.0}, .kinematics = "polar", .platform_size = std::nullopt, .pivot_to_tip = std::nullopt, .toolhead_envelope = std::nullopt}};
    std::optional<TravelRoutingParams> travel_routing{std::nullopt};
    std::optional<CollisionOrderParams> collision_order{std::nullopt};
    std::optional<SupportCheckParams> support_check{std::nullopt};
    bool reachable_tilt_from_machine{true};
    std::optional<SkinParams> skin{std::nullopt};
    std::optional<ReliefParams> relief{std::nullopt};
    std::optional<SkinProjectionParams> skin_projection{SkinProjectionParams{.chord_tolerance = 0.02, .max_rounds = 3, .max_shift = 1.5, .crease_angle_deg = 8.0, .crease_tolerance = 0.0001, .batch = 200000, .in_layer = true}};
    std::optional<PlanarSectionParams> planar_sections{PlanarSectionParams{.angle_tol_deg = 0.5, .flat_tol = 0.05, .match_tol = 0.5, .loose_match_tol = 1.0, .ambiguity_ratio = 2.5, .close_tol = 0.001, .sample_step = 0.05, .simplify_tol = 0.01, .neighbourhood = 2.0, .surface_levels = SurfaceLevelParams{.subdivide = 1.0, .match_tol = 0.5, .loose_match_tol = 1.0, .ambiguity_ratio = 2.5, .far_match_tol = 3.0, .far_ratio = 5.0, .tangent_gradient = 0.17, .rival_tangent_fraction = 0.3, .sample_step = 0.05, .simplify_tol = 0.01, .max_segment = 0.3, .curved_tol = 0.05, .close_tol = 0.001, .neighbours = 8, .complete = true, .cover_tol = 0.4, .uncovered_fraction = 0.95, .fragment_fraction = 0.5, .min_added_length = 2.0, .added_flatness = 0.05, .added_tangent_fraction = 0.02, .added_max_width = 2.0, .added_min_width = 0.4}}};
    RuntimeOptions runtime{RuntimeOptions{.native = false, .gpu = false, .grid_mode = "stamped", .tetgen_worker = true, .tetgen_log = std::nullopt, .speculative_tetgen = true, .step6_threads = std::nullopt, .gcode_workers = std::nullopt}};
};

struct GcodeParams {
    double nozzle_temp{195.0};
    double filament_diameter{1.75};
    double layer_height{0.2};
    double skin_thickness{0.2};
    double line_width{0.4};
    double flow{1.0};
    double print_speed{25.0};
    double travel_speed{80.0};
    double rotation_feed{3000.0};
    double max_feed{12000.0};
    double retract_length{0.8};
    double retract_speed{35.0};
    double retract_min_travel{2.0};
    double travel_clearance{1.0};
    double travel_clearance_max_factor{4.0};
    double pivot_to_tip{46.0};
    double tilt_sign{1.0};
    std::string z_reference{"tip"};
    double b_sign{1.0};
    bool tip_at_bead_top{true};
    bool strict{false};
    std::optional<double> max_y_turns{std::nullopt};
    double platform_margin{1.0};
    double singularity_radius{1e-06};
    int decimals{4};
    std::optional<std::vector<double>> fw_axis_speeds{std::vector<double>{1666.7, 600.0, 133.3, 1666.7}};
    std::optional<double> max_tip_deviation{0.05};
};

struct ToolpathParams {
    double line_width{0.4};
    int wall_count{2};
    double infill_density{0.2};
    double solid_bottom_mm{0.6};
    double solid_top_mm{0.8};
    double max_segment{0.5};
};

struct SliceParams {
    double min_layer_height{0.1};
    double max_layer_height{0.25};
    std::optional<double> layer_height{std::nullopt};
    std::optional<double> first_layer_height{std::nullopt};
    double nozzle_reach{2.0};
    double nozzle_angle_deg{10.0};
    bool enforce_nozzle_limits{true};
    std::string mode{"auto"};
    bool check_head{true};
    std::optional<std::string> head_model{std::nullopt};
    double head_contact_clearance{3.0};
    double head_safety_margin{0.0};
    bool intermediate_layers{true};
    double grid_cell{0.25};
    ToolpathParams toolpath{ToolpathParams{.line_width = 0.4, .wall_count = 2, .infill_density = 0.2, .solid_bottom_mm = 0.6, .solid_top_mm = 0.8, .max_segment = 0.5}};
    double filament_diameter{1.75};
    double flow{1.0};
    double print_speed{40.0};
    double travel_speed{100.0};
    double first_layer_speed{20.0};
    double retract_length{1.0};
    double retract_speed{30.0};
    double z_hop{0.6};
    double nozzle_temp{200.0};
    double bed_temp{50.0};
    bool place_on_bed{true};
    std::optional<std::array<double, 2>> center_xy{std::nullopt};
};

}  // namespace apex::params
