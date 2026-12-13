${
$v ra $.
depth_f_ra $f term ra $.
$v rb $.
depth_f_rb $f term rb $.
$v rc $.
depth_f_rc $f term rc $.
$v rd $.
depth_f_rd $f term rd $.
$v re $.
depth_f_re $f term re $.
${
round_product_h0 $e |- divides ra rb $.
round_product $p |- divides ra * rb rc $= depth_f_ra depth_f_rb depth_f_rb depth_f_rc binop_times tbinop round_product_h0 depth_f_rb depth_f_rb depth_f_rc binop_times tbinop depth_f_rc depth_f_rb depth_f_rc binop_times tbinop eq-refl synth_multiple depth_trans $.
$}
${
round_linear_h0 $e |- divides ra rb $.
round_linear_h1 $e |- divides ra rc $.
round_linear $p |- divides ra + rb * rc rd $= depth_f_ra depth_f_rb depth_f_rc depth_f_rd binop_times tbinop round_linear_h0 depth_f_ra depth_f_rc depth_f_rd round_linear_h1 round_product depth_sum $.
$}
${
round_diff_div_h0 $e |- natdiff ra rb rc $.
round_diff_div_h1 $e |- divides rd rb $.
round_diff_div_h2 $e |- divides rd rc $.
round_diff_div $p |- divides rd ra $= depth_f_rd depth_f_rb depth_f_rc binop_plus tbinop depth_f_ra depth_f_rd depth_f_rb depth_f_rc round_diff_div_h1 round_diff_div_h2 depth_sum depth_f_ra depth_f_rb depth_f_rc binop_plus tbinop depth_f_ra depth_f_rb depth_f_rc round_diff_div_h0 synth_open_natdiff synth_flip synth_replace_value $.
$}
${
round_progress_div_h0 $e |- arithterm ra rb rc rd $.
round_progress_div_h1 $e |- divides re ra $.
round_progress_div_h2 $e |- divides re rb $.
round_progress_div $p |- divides re rd $= depth_f_re depth_f_ra depth_f_rb depth_f_rc binop_times tbinop binop_plus tbinop depth_f_rd depth_f_re depth_f_ra depth_f_rb depth_f_rc round_progress_div_h1 round_progress_div_h2 round_linear depth_f_rd depth_f_ra depth_f_rb depth_f_rc binop_times tbinop binop_plus tbinop depth_f_ra depth_f_rb depth_f_rc depth_f_rd round_progress_div_h0 synth_open_arithterm synth_flip synth_replace_value $.
$}
${
round_diff_chain_h0 $e |- natdiff ra rb rc $.
round_diff_chain_h1 $e |- natdiff rb rd re $.
round_diff_chain $p |- natdiff ra rd + re rc $= depth_f_ra depth_f_rd depth_f_re depth_f_rc binop_plus tbinop depth_f_ra depth_f_rd depth_f_re binop_plus tbinop depth_f_rc binop_plus tbinop depth_f_rd depth_f_re depth_f_rc binop_plus tbinop binop_plus tbinop depth_f_ra depth_f_rb depth_f_rc binop_plus tbinop depth_f_rd depth_f_re binop_plus tbinop depth_f_rc binop_plus tbinop depth_f_ra depth_f_rb depth_f_rc round_diff_chain_h0 synth_open_natdiff depth_f_rb depth_f_rd depth_f_re binop_plus tbinop depth_f_rc depth_f_rc depth_f_rb depth_f_rd depth_f_re round_diff_chain_h1 synth_open_natdiff depth_f_rc eq-refl synth_add_eq synth_chain depth_f_rd depth_f_re depth_f_rc synth_add_assoc synth_chain synth_fold_natdiff $.
$}
${
round_diff_double_h0 $e |- natdiff ra rb rc $.
round_diff_double_h1 $e |- = rc rb $.
round_diff_double $p |- even ra $= depth_f_rb depth_f_ra depth_f_ra depth_f_rb depth_f_rc binop_plus tbinop depth_f_rb depth_f_rb binop_plus tbinop depth_f_ra depth_f_rb depth_f_rc round_diff_double_h0 synth_open_natdiff depth_f_rb depth_f_rb depth_f_rc depth_f_rb depth_f_rb eq-refl round_diff_double_h1 synth_add_eq synth_chain synth_double $.
$}
${
round_progress_double_h0 $e |- arithterm ra rb rc rd $.
round_progress_double_h1 $e |- = ra * rb rc $.
round_progress_double $p |- even rd $= depth_f_rb depth_f_rc binop_times tbinop depth_f_rd depth_f_rd depth_f_ra depth_f_rb depth_f_rc binop_times tbinop binop_plus tbinop depth_f_rb depth_f_rc binop_times tbinop depth_f_rb depth_f_rc binop_times tbinop binop_plus tbinop depth_f_ra depth_f_rb depth_f_rc depth_f_rd round_progress_double_h0 synth_open_arithterm depth_f_ra depth_f_rb depth_f_rc binop_times tbinop depth_f_rb depth_f_rc binop_times tbinop depth_f_rb depth_f_rc binop_times tbinop round_progress_double_h1 depth_f_rb depth_f_rc binop_times tbinop eq-refl synth_add_eq synth_chain synth_double $.
$}
${
round_pair_shift_h0 $e |- inteq ra rb rc rd $.
round_pair_shift $p |- inteq + re ra rb + re rc rd $= depth_f_re depth_f_ra binop_plus tbinop depth_f_rb depth_f_re depth_f_rc binop_plus tbinop depth_f_rd depth_f_re depth_f_ra binop_plus tbinop depth_f_rd binop_plus tbinop depth_f_re depth_f_rc depth_f_rb binop_plus tbinop binop_plus tbinop depth_f_re depth_f_rc binop_plus tbinop depth_f_rb binop_plus tbinop depth_f_re depth_f_ra binop_plus tbinop depth_f_rd binop_plus tbinop depth_f_re depth_f_ra depth_f_rd binop_plus tbinop binop_plus tbinop depth_f_re depth_f_rc depth_f_rb binop_plus tbinop binop_plus tbinop depth_f_re depth_f_ra depth_f_rd synth_add_assoc depth_f_re depth_f_re depth_f_ra depth_f_rd binop_plus tbinop depth_f_rc depth_f_rb binop_plus tbinop depth_f_re eq-refl depth_f_ra depth_f_rb depth_f_rc depth_f_rd round_pair_shift_h0 synth_open_inteq synth_add_eq synth_chain depth_f_re depth_f_rc binop_plus tbinop depth_f_rb binop_plus tbinop depth_f_re depth_f_rc depth_f_rb binop_plus tbinop binop_plus tbinop depth_f_re depth_f_rc depth_f_rb synth_add_assoc synth_flip synth_chain synth_fold_inteq $.
$}
$}
