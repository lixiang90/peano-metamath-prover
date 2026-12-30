$c * + 0 < = BINOP BINPRED LOGBINOP QUANT S abundantnumber and arithsum arithterm beta between binomial composite congruent coprime cube deficientnumber divides divisorcount divisorsum eulerphi even exists factorial fermatnumber fibonacci forall gcdrel ge geomseries geomterm gt iff implies intabs intadd inteq intle intlt intmul intneg lcmrel le licertlower licertlowerstep licertupper licertupperstep lilower liupper lnlower lnqlower lnqupper lnupper logsum logsumstep logtail logterm maxrel mersenne minrel multiplicativeorder natdiff natminusrootle natne not nthrootexact nthrootlower nthrootupper or pellsolution perfectnumber perfectpower pntat positive pow prime primecount properdivides pythagorean qabs qadd qeq qle qlt qmul qneg quadraticresidue qvalid ratabsle ratabslt ratadd ratbetween ratle ratlt ratminusnatrootle ratsub remainder rhat seqat seqprod seqsum sqrtinterval sqrtlower sqrtupper square squarefree sumfoursquares sumtwosquares term valuation var wff |- $.
${ binop_plus $a BINOP + $. $}
${ binop_times $a BINOP * $. $}
${ $v v $. v33h2.0 $f var v $. tvar $a term v $. $}
${ tzero $a term 0 $. $}
${ $v s $. v33h4.0 $f term s $. tsucc $a term S s $. $}
${ $v s t binop $. v33h5.0 $f term s $. v33h5.1 $f term t $. v33h5.2 $f BINOP binop $. tbinop $a term binop s t $. $}
${ logbinopor $a LOGBINOP or $. $}
${ logbinopand $a LOGBINOP and $. $}
${ logbinopimplies $a LOGBINOP implies $. $}
${ logbinopiff $a LOGBINOP iff $. $}
${ binpred_equals $a BINPRED = $. $}
${ binpred_less_than $a BINPRED < $. $}
${ quant_all $a QUANT forall $. $}
${ quant_ex $a QUANT exists $. $}
${ $v s t binpred $. v33h14.0 $f term s $. v33h14.1 $f term t $. v33h14.2 $f BINPRED binpred $. wff_atom $a wff binpred s t $. $}
${ $v psi $. v33h15.0 $f wff psi $. wff_not $a wff not psi $. $}
${ $v logbinop phi psi $. v33h16.0 $f LOGBINOP logbinop $. v33h16.1 $f wff phi $. v33h16.2 $f wff psi $. wff_logbinop $a wff logbinop psi phi $. $}
${ $v v quant phi $. v33h17.0 $f var v $. v33h17.1 $f QUANT quant $. v33h17.2 $f wff phi $. wff_quant $a wff quant v phi $. $}
${ $v phi psi $. v33h18.0 $f wff phi $. v33h18.1 $f wff psi $. ax-1 $a |- implies phi implies psi phi $. $}
${ $v phi psi chi $. v33h19.0 $f wff phi $. v33h19.1 $f wff psi $. v33h19.2 $f wff chi $. ax-2 $a |- implies implies phi implies psi chi implies implies phi psi implies phi chi $. $}
${ $v phi psi $. v33h20.0 $f wff phi $. v33h20.1 $f wff psi $. ax-3 $a |- implies implies not phi not psi implies psi phi $. $}
${ $v phi psi $. v33h21.0 $f wff phi $. v33h21.1 $f wff psi $. v33h21.2 $e |- phi $. v33h21.3 $e |- implies phi psi $. ax-mp $a |- psi $. $}
${ $v phi psi $. v33h22.0 $f wff phi $. v33h22.1 $f wff psi $. bi1 $a |- implies iff phi psi implies phi psi $. $}
${ $v phi psi $. v33h23.0 $f wff phi $. v33h23.1 $f wff psi $. bi2 $a |- implies iff phi psi implies psi phi $. $}
${ $v phi psi $. v33h24.0 $f wff phi $. v33h24.1 $f wff psi $. bi3 $a |- implies implies phi psi implies implies psi phi iff phi psi $. $}
${ $v phi psi $. v33h25.0 $f wff phi $. v33h25.1 $f wff psi $. df-an $a |- iff and phi psi not implies phi not psi $. $}
${ $v phi psi $. v33h26.0 $f wff phi $. v33h26.1 $f wff psi $. df-or $a |- iff or phi psi implies not phi psi $. $}
${ $v t $. v33h27.0 $f term t $. eq-refl $a |- = t t $. $}
${ $v s t $. v33h28.0 $f term s $. v33h28.1 $f term t $. eq-sym $a |- implies = s t = t s $. $}
${ $v s t u $. v33h29.0 $f term s $. v33h29.1 $f term t $. v33h29.2 $f term u $. eq-trans $a |- implies and = s t = t u = s u $. $}
${ $v s0 s1 t0 t1 binpred $. v33h30.0 $f term s0 $. v33h30.1 $f term s1 $. v33h30.2 $f term t0 $. v33h30.3 $f term t1 $. v33h30.4 $f BINPRED binpred $. eq-congr $a |- implies and = s0 s1 = t0 t1 iff binpred s0 t0 binpred s1 t1 $. $}
${ $v s t $. v33h31.0 $f term s $. v33h31.1 $f term t $. eq-suc $a |- implies = s t = S s S t $. $}
${ $v s0 s1 t0 t1 binop $. v33h32.0 $f term s0 $. v33h32.1 $f term s1 $. v33h32.2 $f term t0 $. v33h32.3 $f term t1 $. v33h32.4 $f BINOP binop $. eq-binop $a |- implies and = s0 s1 = t0 t1 = binop s0 t0 binop s1 t1 $. $}
${ $v x quant phi psi chi $. v33h33.0 $f var x $. v33h33.1 $f QUANT quant $. v33h33.2 $f wff phi $. v33h33.3 $f wff psi $. v33h33.4 $f wff chi $. v33h33.5 $e |- implies phi iff psi chi $. $d phi x $. alpha_1 $a |- implies phi iff quant x psi quant x chi $. $}
${ $v x phi chi $. v33h34.0 $f var x $. v33h34.1 $f wff phi $. v33h34.2 $f wff chi $. v33h34.3 $e |- implies phi chi $. $d phi x $. alpha_2 $a |- implies phi forall x chi $. $}
${ $v x y quant phi psi $. v33h35.0 $f var x $. v33h35.1 $f var y $. v33h35.2 $f QUANT quant $. v33h35.3 $f wff phi $. v33h35.4 $f wff psi $. $d phi y $. $d psi x $. $d x y $. alpha_3 $a |- implies forall x forall y implies = x y iff phi psi iff quant x phi quant y psi $. $}
${ $v t x phi $. v33h36.0 $f term t $. v33h36.1 $f var x $. v33h36.2 $f wff phi $. $d t x $. all_elim $a |- implies forall x phi forall x implies = x t phi $. $}
${ $v t x y quant phi chi $. v33h37.0 $f term t $. v33h37.1 $f var x $. v33h37.2 $f var y $. v33h37.3 $f QUANT quant $. v33h37.4 $f wff phi $. v33h37.5 $f wff chi $. v33h37.6 $e |- implies = x t iff phi chi $. $d t y $. $d x y $. all_elim2 $a |- implies = x t iff quant y phi quant y chi $. $}
${ $v t x phi chi $. v33h38.0 $f term t $. v33h38.1 $f var x $. v33h38.2 $f wff phi $. v33h38.3 $f wff chi $. v33h38.4 $e |- implies = x t iff phi chi $. $d chi x $. $d t x $. all_elim3 $a |- implies forall x implies = x t phi chi $. $}
${ $v x phi $. v33h39.0 $f var x $. v33h39.1 $f wff phi $. exists_def $a |- iff exists x phi not forall x not phi $. $}
${ $v x $. v33h40.0 $f var x $. pa_ax1 $a |- not = 0 S x $. $}
${ $v x y $. v33h41.0 $f var x $. v33h41.1 $f var y $. pa_ax2 $a |- implies = S x S y = x y $. $}
${ $v x $. v33h42.0 $f var x $. pa_ax3 $a |- = x + x 0 $. $}
${ $v x y $. v33h43.0 $f var x $. v33h43.1 $f var y $. pa_ax4 $a |- = S + x y + x S y $. $}
${ $v x $. v33h44.0 $f var x $. pa_ax5 $a |- = 0 * x 0 $. $}
${ $v x y $. v33h45.0 $f var x $. v33h45.1 $f var y $. pa_ax6 $a |- = + * x y x * x S y $. $}
${ $v x y z $. v33h46.0 $f var x $. v33h46.1 $f var y $. v33h46.2 $f var z $. $d x z $. $d y z $. pa_ax7 $a |- iff < x y exists z = y + x S z $. $}
${ $v x y phi $. v33h47.0 $f var x $. v33h47.1 $f var y $. v33h47.2 $f wff phi $. $d phi x $. $d x y $. induction $a |- implies and forall y implies = y 0 phi forall x implies forall y implies = y x phi forall y implies = y S x phi forall x forall y implies = y x phi $. $}
${ $v a b $. v33h48.0 $f term a $. v33h48.1 $f term b $. wff_le $a wff le a b $. $}
${ $v a b $. v33h49.0 $f term a $. v33h49.1 $f term b $. wff_divides $a wff divides a b $. $}
${ $v a $. v33h50.0 $f term a $. wff_prime $a wff prime a $. $}
${ $v a $. v33h51.0 $f term a $. wff_even $a wff even a $. $}
${ $v a b c d $. v33h52.0 $f term a $. v33h52.1 $f term b $. v33h52.2 $f term c $. v33h52.3 $f term d $. wff_beta $a wff beta a b c d $. $}
${ $v a b c $. v33h53.0 $f term a $. v33h53.1 $f term b $. v33h53.2 $f term c $. wff_pow $a wff pow a b c $. $}
${ $v a b $. v33h54.0 $f term a $. v33h54.1 $f term b $. wff_primecount $a wff primecount a b $. $}
${ $v a b c d $. v33h55.0 $f term a $. v33h55.1 $f term b $. v33h55.2 $f term c $. v33h55.3 $f term d $. wff_ratle $a wff ratle a b c d $. $}
${ $v a b c d $. v33h56.0 $f term a $. v33h56.1 $f term b $. v33h56.2 $f term c $. v33h56.3 $f term d $. wff_ratlt $a wff ratlt a b c d $. $}
${ $v a b c d e f $. v33h57.0 $f term a $. v33h57.1 $f term b $. v33h57.2 $f term c $. v33h57.3 $f term d $. v33h57.4 $f term e $. v33h57.5 $f term f $. wff_ratadd $a wff ratadd a b c d e f $. $}
${ $v a b c d e f $. v33h58.0 $f term a $. v33h58.1 $f term b $. v33h58.2 $f term c $. v33h58.3 $f term d $. v33h58.4 $f term e $. v33h58.5 $f term f $. wff_ratsub $a wff ratsub a b c d e f $. $}
${ $v a b c d $. v33h59.0 $f term a $. v33h59.1 $f term b $. v33h59.2 $f term c $. v33h59.3 $f term d $. wff_logterm $a wff logterm a b c d $. $}
${ $v a b c d e f $. v33h60.0 $f term a $. v33h60.1 $f term b $. v33h60.2 $f term c $. v33h60.3 $f term d $. v33h60.4 $f term e $. v33h60.5 $f term f $. wff_logsumstep $a wff logsumstep a b c d e f $. $}
${ $v a b c d $. v33h61.0 $f term a $. v33h61.1 $f term b $. v33h61.2 $f term c $. v33h61.3 $f term d $. wff_logsum $a wff logsum a b c d $. $}
${ $v a b c d $. v33h62.0 $f term a $. v33h62.1 $f term b $. v33h62.2 $f term c $. v33h62.3 $f term d $. wff_logtail $a wff logtail a b c d $. $}
${ $v a b c $. v33h63.0 $f term a $. v33h63.1 $f term b $. v33h63.2 $f term c $. wff_lnlower $a wff lnlower a b c $. $}
${ $v a b c $. v33h64.0 $f term a $. v33h64.1 $f term b $. v33h64.2 $f term c $. wff_lnupper $a wff lnupper a b c $. $}
${ $v a b c d $. v33h65.0 $f term a $. v33h65.1 $f term b $. v33h65.2 $f term c $. v33h65.3 $f term d $. wff_lnqlower $a wff lnqlower a b c d $. $}
${ $v a b c d $. v33h66.0 $f term a $. v33h66.1 $f term b $. v33h66.2 $f term c $. v33h66.3 $f term d $. wff_lnqupper $a wff lnqupper a b c d $. $}
${ $v a b c d e f $. v33h67.0 $f term a $. v33h67.1 $f term b $. v33h67.2 $f term c $. v33h67.3 $f term d $. v33h67.4 $f term e $. v33h67.5 $f term f $. wff_licertlowerstep $a wff licertlowerstep a b c d e f $. $}
${ $v a b c d e f $. v33h68.0 $f term a $. v33h68.1 $f term b $. v33h68.2 $f term c $. v33h68.3 $f term d $. v33h68.4 $f term e $. v33h68.5 $f term f $. wff_licertupperstep $a wff licertupperstep a b c d e f $. $}
${ $v a b c d $. v33h69.0 $f term a $. v33h69.1 $f term b $. v33h69.2 $f term c $. v33h69.3 $f term d $. wff_licertlower $a wff licertlower a b c d $. $}
${ $v a b c d $. v33h70.0 $f term a $. v33h70.1 $f term b $. v33h70.2 $f term c $. v33h70.3 $f term d $. wff_licertupper $a wff licertupper a b c d $. $}
${ $v a b c $. v33h71.0 $f term a $. v33h71.1 $f term b $. v33h71.2 $f term c $. wff_lilower $a wff lilower a b c $. $}
${ $v a b c $. v33h72.0 $f term a $. v33h72.1 $f term b $. v33h72.2 $f term c $. wff_liupper $a wff liupper a b c $. $}
${ $v a b c $. v33h73.0 $f term a $. v33h73.1 $f term b $. v33h73.2 $f term c $. wff_pntat $a wff pntat a b c $. $}
${ $v a b c d e f g $. v33h74.0 $f term a $. v33h74.1 $f term b $. v33h74.2 $f term c $. v33h74.3 $f term d $. v33h74.4 $f term e $. v33h74.5 $f term f $. v33h74.6 $f term g $. wff_natminusrootle $a wff natminusrootle a b c d e f g $. $}
${ $v a b c d e f g $. v33h75.0 $f term a $. v33h75.1 $f term b $. v33h75.2 $f term c $. v33h75.3 $f term d $. v33h75.4 $f term e $. v33h75.5 $f term f $. v33h75.6 $f term g $. wff_ratminusnatrootle $a wff ratminusnatrootle a b c d e f g $. $}
${ $v a b $. v33h76.0 $f term a $. v33h76.1 $f term b $. wff_rhat $a wff rhat a b $. $}
${ $v a b $. v33h77.0 $f term a $. v33h77.1 $f term b $. df-le $a |- iff le a b or < a b = a b $. $}
${ $v a b x0 $. v33h78.0 $f term a $. v33h78.1 $f term b $. v33h78.2 $f var x0 $. $d a x0 $. $d b x0 $. df-divides $a |- iff divides a b exists x0 = b * a x0 $. $}
${ $v a x0 $. v33h79.0 $f term a $. v33h79.1 $f var x0 $. $d a x0 $. df-prime $a |- iff prime a and < S 0 a forall x0 implies divides x0 a or = x0 S 0 = x0 a $. $}
${ $v a x0 $. v33h80.0 $f term a $. v33h80.1 $f var x0 $. $d a x0 $. df-even $a |- iff even a exists x0 = a + x0 x0 $. $}
${ $v a b c d x0 $. v33h81.0 $f term a $. v33h81.1 $f term b $. v33h81.2 $f term c $. v33h81.3 $f term d $. v33h81.4 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. $d d x0 $. df-beta $a |- iff beta a b c d and < d S * S c b exists x0 = a + * x0 S * S c b d $. $}
${ $v a b c x0 x1 x2 x3 x4 $. v33h82.0 $f term a $. v33h82.1 $f term b $. v33h82.2 $f term c $. v33h82.3 $f var x0 $. v33h82.4 $f var x1 $. v33h82.5 $f var x2 $. v33h82.6 $f var x3 $. v33h82.7 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-pow $a |- iff pow a b c exists x3 exists x4 and beta x3 x4 0 S 0 and beta x3 x4 b c forall x0 implies < x0 b exists x1 exists x2 and beta x3 x4 x0 x1 and beta x3 x4 S x0 x2 = x2 * x1 a $. $}
${ $v a b x0 x1 x2 x3 x4 $. v33h83.0 $f term a $. v33h83.1 $f term b $. v33h83.2 $f var x0 $. v33h83.3 $f var x1 $. v33h83.4 $f var x2 $. v33h83.5 $f var x3 $. v33h83.6 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-primecount $a |- iff primecount a b exists x3 exists x4 and beta x3 x4 0 0 and beta x3 x4 a b forall x0 implies < x0 a exists x1 exists x2 and beta x3 x4 x0 x1 and beta x3 x4 S x0 x2 and implies prime S x0 = x2 S x1 implies not prime S x0 = x2 x1 $. $}
${ $v a b c d $. v33h84.0 $f term a $. v33h84.1 $f term b $. v33h84.2 $f term c $. v33h84.3 $f term d $. df-ratle $a |- iff ratle a b c d and < 0 b and < 0 d le * a d * c b $. $}
${ $v a b c d $. v33h85.0 $f term a $. v33h85.1 $f term b $. v33h85.2 $f term c $. v33h85.3 $f term d $. df-ratlt $a |- iff ratlt a b c d and < 0 b and < 0 d < * a d * c b $. $}
${ $v a b c d e f $. v33h86.0 $f term a $. v33h86.1 $f term b $. v33h86.2 $f term c $. v33h86.3 $f term d $. v33h86.4 $f term e $. v33h86.5 $f term f $. df-ratadd $a |- iff ratadd a b c d e f and < 0 b and < 0 d and < 0 f = * e * b d * f + * a d * c b $. $}
${ $v a b c d e f $. v33h87.0 $f term a $. v33h87.1 $f term b $. v33h87.2 $f term c $. v33h87.3 $f term d $. v33h87.4 $f term e $. v33h87.5 $f term f $. df-ratsub $a |- iff ratsub a b c d e f ratadd c d e f a b $. $}
${ $v a b c d x0 x1 x2 $. v33h88.0 $f term a $. v33h88.1 $f term b $. v33h88.2 $f term c $. v33h88.3 $f term d $. v33h88.4 $f var x0 $. v33h88.5 $f var x1 $. v33h88.6 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d d x0 $. $d d x1 $. $d d x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-logterm $a |- iff logterm a b c d exists x0 exists x1 exists x2 and = a S x0 and pow x0 S + b b x1 and pow S a S + b b x2 and < 0 d = * c * x2 S + b b * d * S S 0 x1 $. $}
${ $v a b c d e f x0 x1 x2 x3 x4 x5 $. v33h89.0 $f term a $. v33h89.1 $f term b $. v33h89.2 $f term c $. v33h89.3 $f term d $. v33h89.4 $f term e $. v33h89.5 $f term f $. v33h89.6 $f var x0 $. v33h89.7 $f var x1 $. v33h89.8 $f var x2 $. v33h89.9 $f var x3 $. v33h89.10 $f var x4 $. v33h89.11 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d e x0 $. $d e x1 $. $d e x2 $. $d e x3 $. $d e x4 $. $d e x5 $. $d f x0 $. $d f x1 $. $d f x2 $. $d f x3 $. $d f x4 $. $d f x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-logsumstep $a |- iff logsumstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and logterm a f x4 x5 ratadd x0 x1 x4 x5 x2 x3 $. $}
${ $v a b c d x0 x1 x2 x3 x4 $. v33h90.0 $f term a $. v33h90.1 $f term b $. v33h90.2 $f term c $. v33h90.3 $f term d $. v33h90.4 $f var x0 $. v33h90.5 $f var x1 $. v33h90.6 $f var x2 $. v33h90.7 $f var x3 $. v33h90.8 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-logsum $a |- iff logsum a b c d exists x1 exists x2 exists x3 exists x4 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 b c and beta x3 x4 b d forall x0 implies < x0 b logsumstep a x1 x2 x3 x4 x0 $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h91.0 $f term a $. v33h91.1 $f term b $. v33h91.2 $f term c $. v33h91.3 $f term d $. v33h91.4 $f var x0 $. v33h91.5 $f var x1 $. v33h91.6 $f var x2 $. v33h91.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-logtail $a |- iff logtail a b c d exists x0 exists x1 exists x2 exists x3 and = a S x0 and pow x0 S + b b x1 and pow S a S + b b x2 and = * S a S a + * x0 x0 x3 and < 0 d = * c * * x2 S + b b x3 * d * * S S 0 x1 * S a S a $. $}
${ $v a b c x0 x1 x2 $. v33h92.0 $f term a $. v33h92.1 $f term b $. v33h92.2 $f term c $. v33h92.3 $f var x0 $. v33h92.4 $f var x1 $. v33h92.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-lnlower $a |- iff lnlower a b c exists x0 exists x1 exists x2 and logsum a x0 x1 x2 ratlt b c x1 x2 $. $}
${ $v a b c x0 x1 x2 x3 x4 x5 x6 $. v33h93.0 $f term a $. v33h93.1 $f term b $. v33h93.2 $f term c $. v33h93.3 $f var x0 $. v33h93.4 $f var x1 $. v33h93.5 $f var x2 $. v33h93.6 $f var x3 $. v33h93.7 $f var x4 $. v33h93.8 $f var x5 $. v33h93.9 $f var x6 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d a x6 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d b x6 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d c x6 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x0 x6 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x1 x6 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x2 x6 $. $d x3 x4 $. $d x3 x5 $. $d x3 x6 $. $d x4 x5 $. $d x4 x6 $. $d x5 x6 $. df-lnupper $a |- iff lnupper a b c exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 exists x6 and logsum a x0 x1 x2 and logtail a x0 x3 x4 and ratadd x1 x2 x3 x4 x5 x6 ratlt x5 x6 b c $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h94.0 $f term a $. v33h94.1 $f term b $. v33h94.2 $f term c $. v33h94.3 $f term d $. v33h94.4 $f var x0 $. v33h94.5 $f var x1 $. v33h94.6 $f var x2 $. v33h94.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-lnqlower $a |- iff lnqlower a b c d exists x0 exists x1 exists x2 exists x3 and lnlower a x0 x1 and lnupper b x2 x3 ratsub x0 x1 x2 x3 c d $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h95.0 $f term a $. v33h95.1 $f term b $. v33h95.2 $f term c $. v33h95.3 $f term d $. v33h95.4 $f var x0 $. v33h95.5 $f var x1 $. v33h95.6 $f var x2 $. v33h95.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-lnqupper $a |- iff lnqupper a b c d exists x0 exists x1 exists x2 exists x3 and lnupper a x0 x1 and lnlower b x2 x3 ratsub x0 x1 x2 x3 c d $. $}
${ $v a b c d e f x0 x1 x2 x3 x4 x5 $. v33h96.0 $f term a $. v33h96.1 $f term b $. v33h96.2 $f term c $. v33h96.3 $f term d $. v33h96.4 $f term e $. v33h96.5 $f term f $. v33h96.6 $f var x0 $. v33h96.7 $f var x1 $. v33h96.8 $f var x2 $. v33h96.9 $f var x3 $. v33h96.10 $f var x4 $. v33h96.11 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d e x0 $. $d e x1 $. $d e x2 $. $d e x3 $. $d e x4 $. $d e x5 $. $d f x0 $. $d f x1 $. $d f x2 $. $d f x3 $. $d f x4 $. $d f x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-licertlowerstep $a |- iff licertlowerstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and lnqupper + * S S 0 a S f a x4 x5 ratadd x0 x1 x5 * a x4 x2 x3 $. $}
${ $v a b c d e f x0 x1 x2 x3 x4 x5 $. v33h97.0 $f term a $. v33h97.1 $f term b $. v33h97.2 $f term c $. v33h97.3 $f term d $. v33h97.4 $f term e $. v33h97.5 $f term f $. v33h97.6 $f var x0 $. v33h97.7 $f var x1 $. v33h97.8 $f var x2 $. v33h97.9 $f var x3 $. v33h97.10 $f var x4 $. v33h97.11 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d e x0 $. $d e x1 $. $d e x2 $. $d e x3 $. $d e x4 $. $d e x5 $. $d f x0 $. $d f x1 $. $d f x2 $. $d f x3 $. $d f x4 $. $d f x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-licertupperstep $a |- iff licertupperstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and lnqlower + * S S 0 a f a x4 x5 ratadd x0 x1 x5 * a x4 x2 x3 $. $}
${ $v a b c d x0 x1 x2 x3 x4 x5 $. v33h98.0 $f term a $. v33h98.1 $f term b $. v33h98.2 $f term c $. v33h98.3 $f term d $. v33h98.4 $f var x0 $. v33h98.5 $f var x1 $. v33h98.6 $f var x2 $. v33h98.7 $f var x3 $. v33h98.8 $f var x4 $. v33h98.9 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-licertlower $a |- iff licertlower a b c d exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and = a + S S 0 x0 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 * x0 b c and beta x3 x4 * x0 b d forall x5 implies < x5 * x0 b licertlowerstep b x1 x2 x3 x4 x5 $. $}
${ $v a b c d x0 x1 x2 x3 x4 x5 $. v33h99.0 $f term a $. v33h99.1 $f term b $. v33h99.2 $f term c $. v33h99.3 $f term d $. v33h99.4 $f var x0 $. v33h99.5 $f var x1 $. v33h99.6 $f var x2 $. v33h99.7 $f var x3 $. v33h99.8 $f var x4 $. v33h99.9 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-licertupper $a |- iff licertupper a b c d exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and = a + S S 0 x0 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 * x0 b c and beta x3 x4 * x0 b d forall x5 implies < x5 * x0 b licertupperstep b x1 x2 x3 x4 x5 $. $}
${ $v a b c x0 x1 x2 $. v33h100.0 $f term a $. v33h100.1 $f term b $. v33h100.2 $f term c $. v33h100.3 $f var x0 $. v33h100.4 $f var x1 $. v33h100.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-lilower $a |- iff lilower a b c exists x0 exists x1 exists x2 and licertlower a x0 x1 x2 ratlt b c x1 x2 $. $}
${ $v a b c x0 x1 x2 $. v33h101.0 $f term a $. v33h101.1 $f term b $. v33h101.2 $f term c $. v33h101.3 $f var x0 $. v33h101.4 $f var x1 $. v33h101.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-liupper $a |- iff liupper a b c exists x0 exists x1 exists x2 and licertupper a x0 x1 x2 ratlt x1 x2 b c $. $}
${ $v a b c x0 x1 x2 x3 x4 $. v33h102.0 $f term a $. v33h102.1 $f term b $. v33h102.2 $f term c $. v33h102.3 $f var x0 $. v33h102.4 $f var x1 $. v33h102.5 $f var x2 $. v33h102.6 $f var x3 $. v33h102.7 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-pntat $a |- iff pntat a b c exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and < 0 c and primecount a x0 and lnlower a x1 x2 and lnupper a x3 x4 and < * c * x0 x3 * + c b * a x4 < * c * a x2 + * c * x0 x1 * b * a x2 $. $}
${ $v a b c d e f g x0 $. v33h103.0 $f term a $. v33h103.1 $f term b $. v33h103.2 $f term c $. v33h103.3 $f term d $. v33h103.4 $f term e $. v33h103.5 $f term f $. v33h103.6 $f term g $. v33h103.7 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. $d d x0 $. $d e x0 $. $d f x0 $. $d g x0 $. df-natminusrootle $a |- iff natminusrootle a b c d e f g and < 0 c and < 0 g or le * a c b exists x0 and = * a c + b x0 le * * x0 x0 * g g * * * d d e * * f f * c c $. $}
${ $v a b c d e f g x0 $. v33h104.0 $f term a $. v33h104.1 $f term b $. v33h104.2 $f term c $. v33h104.3 $f term d $. v33h104.4 $f term e $. v33h104.5 $f term f $. v33h104.6 $f term g $. v33h104.7 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. $d d x0 $. $d e x0 $. $d f x0 $. $d g x0 $. df-ratminusnatrootle $a |- iff ratminusnatrootle a b c d e f g and < 0 c and < 0 g or le b * a c exists x0 and = b + * a c x0 le * * x0 x0 * g g * * * d d e * * f f * c c $. $}
${ $v a b x0 x1 x2 x3 x4 x5 x6 $. v33h105.0 $f term a $. v33h105.1 $f term b $. v33h105.2 $f var x0 $. v33h105.3 $f var x1 $. v33h105.4 $f var x2 $. v33h105.5 $f var x3 $. v33h105.6 $f var x4 $. v33h105.7 $f var x5 $. v33h105.8 $f var x6 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d a x6 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d b x6 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x0 x6 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x1 x6 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x2 x6 $. $d x3 x4 $. $d x3 x5 $. $d x3 x6 $. $d x4 x5 $. $d x4 x6 $. $d x5 x6 $. df-rhat $a |- iff rhat a b exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 exists x6 and primecount a x0 and lilower a x1 x2 and liupper a x3 x4 and lnlower a x5 x6 and natminusrootle x0 x1 x2 b a x5 x6 ratminusnatrootle x0 x3 x4 b a x5 x6 $. $}
${ $v a b $. v33h106.0 $f term a $. v33h106.1 $f term b $. wff_natne $a wff natne a b $. $}
${ $v a $. v33h107.0 $f term a $. wff_positive $a wff positive a $. $}
${ $v a b $. v33h108.0 $f term a $. v33h108.1 $f term b $. wff_ge $a wff ge a b $. $}
${ $v a b $. v33h109.0 $f term a $. v33h109.1 $f term b $. wff_gt $a wff gt a b $. $}
${ $v a b c $. v33h110.0 $f term a $. v33h110.1 $f term b $. v33h110.2 $f term c $. wff_between $a wff between a b c $. $}
${ $v a b c $. v33h111.0 $f term a $. v33h111.1 $f term b $. v33h111.2 $f term c $. wff_natdiff $a wff natdiff a b c $. $}
${ $v a b c $. v33h112.0 $f term a $. v33h112.1 $f term b $. v33h112.2 $f term c $. wff_minrel $a wff minrel a b c $. $}
${ $v a b c $. v33h113.0 $f term a $. v33h113.1 $f term b $. v33h113.2 $f term c $. wff_maxrel $a wff maxrel a b c $. $}
${ $v a b $. v33h114.0 $f term a $. v33h114.1 $f term b $. wff_properdivides $a wff properdivides a b $. $}
${ $v a $. v33h115.0 $f term a $. wff_composite $a wff composite a $. $}
${ $v a b $. v33h116.0 $f term a $. v33h116.1 $f term b $. wff_coprime $a wff coprime a b $. $}
${ $v a b c $. v33h117.0 $f term a $. v33h117.1 $f term b $. v33h117.2 $f term c $. wff_gcdrel $a wff gcdrel a b c $. $}
${ $v a b c $. v33h118.0 $f term a $. v33h118.1 $f term b $. v33h118.2 $f term c $. wff_lcmrel $a wff lcmrel a b c $. $}
${ $v a b c $. v33h119.0 $f term a $. v33h119.1 $f term b $. v33h119.2 $f term c $. wff_congruent $a wff congruent a b c $. $}
${ $v a b c $. v33h120.0 $f term a $. v33h120.1 $f term b $. v33h120.2 $f term c $. wff_remainder $a wff remainder a b c $. $}
${ $v a $. v33h121.0 $f term a $. wff_square $a wff square a $. $}
${ $v a $. v33h122.0 $f term a $. wff_cube $a wff cube a $. $}
${ $v a $. v33h123.0 $f term a $. wff_sumtwosquares $a wff sumtwosquares a $. $}
${ $v a $. v33h124.0 $f term a $. wff_sumfoursquares $a wff sumfoursquares a $. $}
${ $v a b c $. v33h125.0 $f term a $. v33h125.1 $f term b $. v33h125.2 $f term c $. wff_pythagorean $a wff pythagorean a b c $. $}
${ $v a b c $. v33h126.0 $f term a $. v33h126.1 $f term b $. v33h126.2 $f term c $. wff_pellsolution $a wff pellsolution a b c $. $}
${ $v a b $. v33h127.0 $f term a $. v33h127.1 $f term b $. wff_quadraticresidue $a wff quadraticresidue a b $. $}
${ $v a $. v33h128.0 $f term a $. wff_squarefree $a wff squarefree a $. $}
${ $v a b c $. v33h129.0 $f term a $. v33h129.1 $f term b $. v33h129.2 $f term c $. wff_valuation $a wff valuation a b c $. $}
${ $v a $. v33h130.0 $f term a $. wff_perfectpower $a wff perfectpower a $. $}
${ $v a b c $. v33h131.0 $f term a $. v33h131.1 $f term b $. v33h131.2 $f term c $. wff_multiplicativeorder $a wff multiplicativeorder a b c $. $}
${ $v a b $. v33h132.0 $f term a $. v33h132.1 $f term b $. wff_mersenne $a wff mersenne a b $. $}
${ $v a b $. v33h133.0 $f term a $. v33h133.1 $f term b $. wff_fermatnumber $a wff fermatnumber a b $. $}
${ $v a b c d $. v33h134.0 $f term a $. v33h134.1 $f term b $. v33h134.2 $f term c $. v33h134.3 $f term d $. wff_seqat $a wff seqat a b c d $. $}
${ $v a b c d $. v33h135.0 $f term a $. v33h135.1 $f term b $. v33h135.2 $f term c $. v33h135.3 $f term d $. wff_seqsum $a wff seqsum a b c d $. $}
${ $v a b c d $. v33h136.0 $f term a $. v33h136.1 $f term b $. v33h136.2 $f term c $. v33h136.3 $f term d $. wff_seqprod $a wff seqprod a b c d $. $}
${ $v a b $. v33h137.0 $f term a $. v33h137.1 $f term b $. wff_factorial $a wff factorial a b $. $}
${ $v a b $. v33h138.0 $f term a $. v33h138.1 $f term b $. wff_fibonacci $a wff fibonacci a b $. $}
${ $v a b c $. v33h139.0 $f term a $. v33h139.1 $f term b $. v33h139.2 $f term c $. wff_binomial $a wff binomial a b c $. $}
${ $v a b c d $. v33h140.0 $f term a $. v33h140.1 $f term b $. v33h140.2 $f term c $. v33h140.3 $f term d $. wff_arithterm $a wff arithterm a b c d $. $}
${ $v a b c d $. v33h141.0 $f term a $. v33h141.1 $f term b $. v33h141.2 $f term c $. v33h141.3 $f term d $. wff_geomterm $a wff geomterm a b c d $. $}
${ $v a b c d $. v33h142.0 $f term a $. v33h142.1 $f term b $. v33h142.2 $f term c $. v33h142.3 $f term d $. wff_arithsum $a wff arithsum a b c d $. $}
${ $v a b c d $. v33h143.0 $f term a $. v33h143.1 $f term b $. v33h143.2 $f term c $. v33h143.3 $f term d $. wff_geomseries $a wff geomseries a b c d $. $}
${ $v a b $. v33h144.0 $f term a $. v33h144.1 $f term b $. wff_divisorcount $a wff divisorcount a b $. $}
${ $v a b $. v33h145.0 $f term a $. v33h145.1 $f term b $. wff_divisorsum $a wff divisorsum a b $. $}
${ $v a b $. v33h146.0 $f term a $. v33h146.1 $f term b $. wff_eulerphi $a wff eulerphi a b $. $}
${ $v a $. v33h147.0 $f term a $. wff_perfectnumber $a wff perfectnumber a $. $}
${ $v a $. v33h148.0 $f term a $. wff_abundantnumber $a wff abundantnumber a $. $}
${ $v a $. v33h149.0 $f term a $. wff_deficientnumber $a wff deficientnumber a $. $}
${ $v a b c d $. v33h150.0 $f term a $. v33h150.1 $f term b $. v33h150.2 $f term c $. v33h150.3 $f term d $. wff_inteq $a wff inteq a b c d $. $}
${ $v a b c d $. v33h151.0 $f term a $. v33h151.1 $f term b $. v33h151.2 $f term c $. v33h151.3 $f term d $. wff_intle $a wff intle a b c d $. $}
${ $v a b c d $. v33h152.0 $f term a $. v33h152.1 $f term b $. v33h152.2 $f term c $. v33h152.3 $f term d $. wff_intlt $a wff intlt a b c d $. $}
${ $v a b c d e f $. v33h153.0 $f term a $. v33h153.1 $f term b $. v33h153.2 $f term c $. v33h153.3 $f term d $. v33h153.4 $f term e $. v33h153.5 $f term f $. wff_intadd $a wff intadd a b c d e f $. $}
${ $v a b c d e f $. v33h154.0 $f term a $. v33h154.1 $f term b $. v33h154.2 $f term c $. v33h154.3 $f term d $. v33h154.4 $f term e $. v33h154.5 $f term f $. wff_intmul $a wff intmul a b c d e f $. $}
${ $v a b c d $. v33h155.0 $f term a $. v33h155.1 $f term b $. v33h155.2 $f term c $. v33h155.3 $f term d $. wff_intneg $a wff intneg a b c d $. $}
${ $v a b c $. v33h156.0 $f term a $. v33h156.1 $f term b $. v33h156.2 $f term c $. wff_intabs $a wff intabs a b c $. $}
${ $v a b c $. v33h157.0 $f term a $. v33h157.1 $f term b $. v33h157.2 $f term c $. wff_qvalid $a wff qvalid a b c $. $}
${ $v a b c d e f $. v33h158.0 $f term a $. v33h158.1 $f term b $. v33h158.2 $f term c $. v33h158.3 $f term d $. v33h158.4 $f term e $. v33h158.5 $f term f $. wff_qeq $a wff qeq a b c d e f $. $}
${ $v a b c d e f $. v33h159.0 $f term a $. v33h159.1 $f term b $. v33h159.2 $f term c $. v33h159.3 $f term d $. v33h159.4 $f term e $. v33h159.5 $f term f $. wff_qle $a wff qle a b c d e f $. $}
${ $v a b c d e f $. v33h160.0 $f term a $. v33h160.1 $f term b $. v33h160.2 $f term c $. v33h160.3 $f term d $. v33h160.4 $f term e $. v33h160.5 $f term f $. wff_qlt $a wff qlt a b c d e f $. $}
${ $v a b c d e f g h i $. v33h161.0 $f term a $. v33h161.1 $f term b $. v33h161.2 $f term c $. v33h161.3 $f term d $. v33h161.4 $f term e $. v33h161.5 $f term f $. v33h161.6 $f term g $. v33h161.7 $f term h $. v33h161.8 $f term i $. wff_qadd $a wff qadd a b c d e f g h i $. $}
${ $v a b c d e f g h i $. v33h162.0 $f term a $. v33h162.1 $f term b $. v33h162.2 $f term c $. v33h162.3 $f term d $. v33h162.4 $f term e $. v33h162.5 $f term f $. v33h162.6 $f term g $. v33h162.7 $f term h $. v33h162.8 $f term i $. wff_qmul $a wff qmul a b c d e f g h i $. $}
${ $v a b c d e f $. v33h163.0 $f term a $. v33h163.1 $f term b $. v33h163.2 $f term c $. v33h163.3 $f term d $. v33h163.4 $f term e $. v33h163.5 $f term f $. wff_qneg $a wff qneg a b c d e f $. $}
${ $v a b c d e $. v33h164.0 $f term a $. v33h164.1 $f term b $. v33h164.2 $f term c $. v33h164.3 $f term d $. v33h164.4 $f term e $. wff_qabs $a wff qabs a b c d e $. $}
${ $v a b c d e f $. v33h165.0 $f term a $. v33h165.1 $f term b $. v33h165.2 $f term c $. v33h165.3 $f term d $. v33h165.4 $f term e $. v33h165.5 $f term f $. wff_ratbetween $a wff ratbetween a b c d e f $. $}
${ $v a b c d e f $. v33h166.0 $f term a $. v33h166.1 $f term b $. v33h166.2 $f term c $. v33h166.3 $f term d $. v33h166.4 $f term e $. v33h166.5 $f term f $. wff_ratabsle $a wff ratabsle a b c d e f $. $}
${ $v a b c d e f $. v33h167.0 $f term a $. v33h167.1 $f term b $. v33h167.2 $f term c $. v33h167.3 $f term d $. v33h167.4 $f term e $. v33h167.5 $f term f $. wff_ratabslt $a wff ratabslt a b c d e f $. $}
${ $v a b c $. v33h168.0 $f term a $. v33h168.1 $f term b $. v33h168.2 $f term c $. wff_sqrtlower $a wff sqrtlower a b c $. $}
${ $v a b c $. v33h169.0 $f term a $. v33h169.1 $f term b $. v33h169.2 $f term c $. wff_sqrtupper $a wff sqrtupper a b c $. $}
${ $v a b c d e $. v33h170.0 $f term a $. v33h170.1 $f term b $. v33h170.2 $f term c $. v33h170.3 $f term d $. v33h170.4 $f term e $. wff_sqrtinterval $a wff sqrtinterval a b c d e $. $}
${ $v a b c d $. v33h171.0 $f term a $. v33h171.1 $f term b $. v33h171.2 $f term c $. v33h171.3 $f term d $. wff_nthrootlower $a wff nthrootlower a b c d $. $}
${ $v a b c d $. v33h172.0 $f term a $. v33h172.1 $f term b $. v33h172.2 $f term c $. v33h172.3 $f term d $. wff_nthrootupper $a wff nthrootupper a b c d $. $}
${ $v a b c d $. v33h173.0 $f term a $. v33h173.1 $f term b $. v33h173.2 $f term c $. v33h173.3 $f term d $. wff_nthrootexact $a wff nthrootexact a b c d $. $}
${ $v a b $. v33h174.0 $f term a $. v33h174.1 $f term b $. df-natne $a |- iff natne a b not = a b $. $}
${ $v a $. v33h175.0 $f term a $. df-positive $a |- iff positive a < 0 a $. $}
${ $v a b $. v33h176.0 $f term a $. v33h176.1 $f term b $. df-ge $a |- iff ge a b le b a $. $}
${ $v a b $. v33h177.0 $f term a $. v33h177.1 $f term b $. df-gt $a |- iff gt a b < b a $. $}
${ $v a b c $. v33h178.0 $f term a $. v33h178.1 $f term b $. v33h178.2 $f term c $. df-between $a |- iff between a b c and le a b le b c $. $}
${ $v a b c $. v33h179.0 $f term a $. v33h179.1 $f term b $. v33h179.2 $f term c $. df-natdiff $a |- iff natdiff a b c = a + b c $. $}
${ $v a b c $. v33h180.0 $f term a $. v33h180.1 $f term b $. v33h180.2 $f term c $. df-minrel $a |- iff minrel a b c or and le a b = c a and le b a = c b $. $}
${ $v a b c $. v33h181.0 $f term a $. v33h181.1 $f term b $. v33h181.2 $f term c $. df-maxrel $a |- iff maxrel a b c or and le a b = c b and le b a = c a $. $}
${ $v a b $. v33h182.0 $f term a $. v33h182.1 $f term b $. df-properdivides $a |- iff properdivides a b and divides a b < a b $. $}
${ $v a x0 x1 $. v33h183.0 $f term a $. v33h183.1 $f var x0 $. v33h183.2 $f var x1 $. $d a x0 $. $d a x1 $. $d x0 x1 $. df-composite $a |- iff composite a exists x0 exists x1 and < S 0 x0 and < S 0 x1 = a * x0 x1 $. $}
${ $v a b x0 $. v33h184.0 $f term a $. v33h184.1 $f term b $. v33h184.2 $f var x0 $. $d a x0 $. $d b x0 $. df-coprime $a |- iff coprime a b forall x0 implies and divides x0 a divides x0 b = x0 S 0 $. $}
${ $v a b c x0 $. v33h185.0 $f term a $. v33h185.1 $f term b $. v33h185.2 $f term c $. v33h185.3 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. df-gcdrel $a |- iff gcdrel a b c and divides c a and divides c b forall x0 implies and divides x0 a divides x0 b divides x0 c $. $}
${ $v a b c x0 $. v33h186.0 $f term a $. v33h186.1 $f term b $. v33h186.2 $f term c $. v33h186.3 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. df-lcmrel $a |- iff lcmrel a b c and divides a c and divides b c forall x0 implies and divides a x0 divides b x0 divides c x0 $. $}
${ $v a b c x0 x1 $. v33h187.0 $f term a $. v33h187.1 $f term b $. v33h187.2 $f term c $. v33h187.3 $f var x0 $. v33h187.4 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d x0 x1 $. df-congruent $a |- iff congruent a b c and positive c exists x0 exists x1 = + a * c x0 + b * c x1 $. $}
${ $v a b c $. v33h188.0 $f term a $. v33h188.1 $f term b $. v33h188.2 $f term c $. df-remainder $a |- iff remainder a b c and < c b congruent a c b $. $}
${ $v a x0 $. v33h189.0 $f term a $. v33h189.1 $f var x0 $. $d a x0 $. df-square $a |- iff square a exists x0 = a * x0 x0 $. $}
${ $v a x0 $. v33h190.0 $f term a $. v33h190.1 $f var x0 $. $d a x0 $. df-cube $a |- iff cube a exists x0 = a * * x0 x0 x0 $. $}
${ $v a x0 x1 $. v33h191.0 $f term a $. v33h191.1 $f var x0 $. v33h191.2 $f var x1 $. $d a x0 $. $d a x1 $. $d x0 x1 $. df-sumtwosquares $a |- iff sumtwosquares a exists x0 exists x1 = a + * x0 x0 * x1 x1 $. $}
${ $v a x0 x1 x2 x3 $. v33h192.0 $f term a $. v33h192.1 $f var x0 $. v33h192.2 $f var x1 $. v33h192.3 $f var x2 $. v33h192.4 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-sumfoursquares $a |- iff sumfoursquares a exists x0 exists x1 exists x2 exists x3 = a + * x0 x0 + * x1 x1 + * x2 x2 * x3 x3 $. $}
${ $v a b c $. v33h193.0 $f term a $. v33h193.1 $f term b $. v33h193.2 $f term c $. df-pythagorean $a |- iff pythagorean a b c = + * a a * b b * c c $. $}
${ $v a b c $. v33h194.0 $f term a $. v33h194.1 $f term b $. v33h194.2 $f term c $. df-pellsolution $a |- iff pellsolution a b c = * b b + S 0 * a * c c $. $}
${ $v a b x0 $. v33h195.0 $f term a $. v33h195.1 $f term b $. v33h195.2 $f var x0 $. $d a x0 $. $d b x0 $. df-quadraticresidue $a |- iff quadraticresidue a b and positive b exists x0 congruent * x0 x0 a b $. $}
${ $v a x0 $. v33h196.0 $f term a $. v33h196.1 $f var x0 $. $d a x0 $. df-squarefree $a |- iff squarefree a forall x0 implies divides * x0 x0 a = x0 S 0 $. $}
${ $v a b c x0 x1 $. v33h197.0 $f term a $. v33h197.1 $f term b $. v33h197.2 $f term c $. v33h197.3 $f var x0 $. v33h197.4 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d x0 x1 $. df-valuation $a |- iff valuation a b c and prime a and positive b exists x0 exists x1 and pow a c x0 and pow a S c x1 and divides x0 b not divides x1 b $. $}
${ $v a x0 x1 $. v33h198.0 $f term a $. v33h198.1 $f var x0 $. v33h198.2 $f var x1 $. $d a x0 $. $d a x1 $. $d x0 x1 $. df-perfectpower $a |- iff perfectpower a exists x0 exists x1 and < S 0 x0 and < S 0 x1 pow x0 x1 a $. $}
${ $v a b c x0 x1 x2 $. v33h199.0 $f term a $. v33h199.1 $f term b $. v33h199.2 $f term c $. v33h199.3 $f var x0 $. v33h199.4 $f var x1 $. v33h199.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-multiplicativeorder $a |- iff multiplicativeorder a b c and < S 0 b and coprime a b and < 0 c and exists x0 and pow a c x0 congruent x0 S 0 b forall x1 implies and < 0 x1 < x1 c exists x2 and pow a x1 x2 not congruent x2 S 0 b $. $}
${ $v a b x0 $. v33h200.0 $f term a $. v33h200.1 $f term b $. v33h200.2 $f var x0 $. $d a x0 $. $d b x0 $. df-mersenne $a |- iff mersenne a b exists x0 and pow S S 0 b x0 = x0 S a $. $}
${ $v a b x0 x1 $. v33h201.0 $f term a $. v33h201.1 $f term b $. v33h201.2 $f var x0 $. v33h201.3 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d x0 x1 $. df-fermatnumber $a |- iff fermatnumber a b exists x0 exists x1 and pow S S 0 b x0 and pow S S 0 x0 x1 = a S x1 $. $}
${ $v a b c d $. v33h202.0 $f term a $. v33h202.1 $f term b $. v33h202.2 $f term c $. v33h202.3 $f term d $. df-seqat $a |- iff seqat a b c d beta a b c d $. $}
${ $v a b c d x0 x1 x2 x3 x4 x5 $. v33h203.0 $f term a $. v33h203.1 $f term b $. v33h203.2 $f term c $. v33h203.3 $f term d $. v33h203.4 $f var x0 $. v33h203.5 $f var x1 $. v33h203.6 $f var x2 $. v33h203.7 $f var x3 $. v33h203.8 $f var x4 $. v33h203.9 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-seqsum $a |- iff seqsum a b c d exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 c d forall x2 implies < x2 c exists x3 exists x4 exists x5 and seqat a b x2 x3 and seqat x0 x1 x2 x4 and seqat x0 x1 S x2 x5 = x5 + x4 x3 $. $}
${ $v a b c d x0 x1 x2 x3 x4 x5 $. v33h204.0 $f term a $. v33h204.1 $f term b $. v33h204.2 $f term c $. v33h204.3 $f term d $. v33h204.4 $f var x0 $. v33h204.5 $f var x1 $. v33h204.6 $f var x2 $. v33h204.7 $f var x3 $. v33h204.8 $f var x4 $. v33h204.9 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-seqprod $a |- iff seqprod a b c d exists x0 exists x1 and seqat x0 x1 0 S 0 and seqat x0 x1 c d forall x2 implies < x2 c exists x3 exists x4 exists x5 and seqat a b x2 x3 and seqat x0 x1 x2 x4 and seqat x0 x1 S x2 x5 = x5 * x4 x3 $. $}
${ $v a b x0 x1 x2 x3 x4 $. v33h205.0 $f term a $. v33h205.1 $f term b $. v33h205.2 $f var x0 $. v33h205.3 $f var x1 $. v33h205.4 $f var x2 $. v33h205.5 $f var x3 $. v33h205.6 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-factorial $a |- iff factorial a b exists x0 exists x1 and seqat x0 x1 0 S 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 = x4 * x3 S x2 $. $}
${ $v a b x0 x1 x2 x3 x4 x5 $. v33h206.0 $f term a $. v33h206.1 $f term b $. v33h206.2 $f var x0 $. v33h206.3 $f var x1 $. v33h206.4 $f var x2 $. v33h206.5 $f var x3 $. v33h206.6 $f var x4 $. v33h206.7 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-fibonacci $a |- iff fibonacci a b exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 S 0 S 0 and seqat x0 x1 a b forall x2 implies < S x2 a exists x3 exists x4 exists x5 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and seqat x0 x1 S S x2 x5 = x5 + x3 x4 $. $}
${ $v a b c x0 x1 x2 x3 $. v33h207.0 $f term a $. v33h207.1 $f term b $. v33h207.2 $f term c $. v33h207.3 $f var x0 $. v33h207.4 $f var x1 $. v33h207.5 $f var x2 $. v33h207.6 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-binomial $a |- iff binomial a b c or exists x0 exists x1 exists x2 exists x3 and natdiff a b x0 and factorial a x1 and factorial b x2 and factorial x0 x3 = x1 * c * x2 x3 and < a b = c 0 $. $}
${ $v a b c d $. v33h208.0 $f term a $. v33h208.1 $f term b $. v33h208.2 $f term c $. v33h208.3 $f term d $. df-arithterm $a |- iff arithterm a b c d = d + a * b c $. $}
${ $v a b c d x0 $. v33h209.0 $f term a $. v33h209.1 $f term b $. v33h209.2 $f term c $. v33h209.3 $f term d $. v33h209.4 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. $d d x0 $. df-geomterm $a |- iff geomterm a b c d exists x0 and pow b c x0 = d * a x0 $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h210.0 $f term a $. v33h210.1 $f term b $. v33h210.2 $f term c $. v33h210.3 $f term d $. v33h210.4 $f var x0 $. v33h210.5 $f var x1 $. v33h210.6 $f var x2 $. v33h210.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-arithsum $a |- iff arithsum a b c d exists x0 exists x1 and seqsum x0 x1 c d forall x2 implies < x2 c exists x3 and seqat x0 x1 x2 x3 arithterm a b x2 x3 $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h211.0 $f term a $. v33h211.1 $f term b $. v33h211.2 $f term c $. v33h211.3 $f term d $. v33h211.4 $f var x0 $. v33h211.5 $f var x1 $. v33h211.6 $f var x2 $. v33h211.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-geomseries $a |- iff geomseries a b c d exists x0 exists x1 and seqsum x0 x1 c d forall x2 implies < x2 c exists x3 and seqat x0 x1 x2 x3 geomterm a b x2 x3 $. $}
${ $v a b x0 x1 x2 x3 x4 $. v33h212.0 $f term a $. v33h212.1 $f term b $. v33h212.2 $f var x0 $. v33h212.3 $f var x1 $. v33h212.4 $f var x2 $. v33h212.5 $f var x3 $. v33h212.6 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-divisorcount $a |- iff divisorcount a b and positive a exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and implies divides S x2 a = x4 S x3 implies not divides S x2 a = x4 x3 $. $}
${ $v a b x0 x1 x2 x3 x4 $. v33h213.0 $f term a $. v33h213.1 $f term b $. v33h213.2 $f var x0 $. v33h213.3 $f var x1 $. v33h213.4 $f var x2 $. v33h213.5 $f var x3 $. v33h213.6 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-divisorsum $a |- iff divisorsum a b and positive a exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and implies divides S x2 a = x4 + x3 S x2 implies not divides S x2 a = x4 x3 $. $}
${ $v a b x0 x1 x2 x3 x4 $. v33h214.0 $f term a $. v33h214.1 $f term b $. v33h214.2 $f var x0 $. v33h214.3 $f var x1 $. v33h214.4 $f var x2 $. v33h214.5 $f var x3 $. v33h214.6 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-eulerphi $a |- iff eulerphi a b and positive a exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and implies coprime S x2 a = x4 S x3 implies not coprime S x2 a = x4 x3 $. $}
${ $v a x0 $. v33h215.0 $f term a $. v33h215.1 $f var x0 $. $d a x0 $. df-perfectnumber $a |- iff perfectnumber a and positive a exists x0 and divisorsum a x0 = x0 + a a $. $}
${ $v a x0 $. v33h216.0 $f term a $. v33h216.1 $f var x0 $. $d a x0 $. df-abundantnumber $a |- iff abundantnumber a and positive a exists x0 and divisorsum a x0 < + a a x0 $. $}
${ $v a x0 $. v33h217.0 $f term a $. v33h217.1 $f var x0 $. $d a x0 $. df-deficientnumber $a |- iff deficientnumber a and positive a exists x0 and divisorsum a x0 < x0 + a a $. $}
${ $v a b c d $. v33h218.0 $f term a $. v33h218.1 $f term b $. v33h218.2 $f term c $. v33h218.3 $f term d $. df-inteq $a |- iff inteq a b c d = + a d + c b $. $}
${ $v a b c d $. v33h219.0 $f term a $. v33h219.1 $f term b $. v33h219.2 $f term c $. v33h219.3 $f term d $. df-intle $a |- iff intle a b c d le + a d + c b $. $}
${ $v a b c d $. v33h220.0 $f term a $. v33h220.1 $f term b $. v33h220.2 $f term c $. v33h220.3 $f term d $. df-intlt $a |- iff intlt a b c d < + a d + c b $. $}
${ $v a b c d e f $. v33h221.0 $f term a $. v33h221.1 $f term b $. v33h221.2 $f term c $. v33h221.3 $f term d $. v33h221.4 $f term e $. v33h221.5 $f term f $. df-intadd $a |- iff intadd a b c d e f inteq e f + a c + b d $. $}
${ $v a b c d e f $. v33h222.0 $f term a $. v33h222.1 $f term b $. v33h222.2 $f term c $. v33h222.3 $f term d $. v33h222.4 $f term e $. v33h222.5 $f term f $. df-intmul $a |- iff intmul a b c d e f inteq e f + * a c * b d + * a d * b c $. $}
${ $v a b c d $. v33h223.0 $f term a $. v33h223.1 $f term b $. v33h223.2 $f term c $. v33h223.3 $f term d $. df-intneg $a |- iff intneg a b c d inteq c d b a $. $}
${ $v a b c $. v33h224.0 $f term a $. v33h224.1 $f term b $. v33h224.2 $f term c $. df-intabs $a |- iff intabs a b c or = a + b c = b + a c $. $}
${ $v a b c $. v33h225.0 $f term a $. v33h225.1 $f term b $. v33h225.2 $f term c $. df-qvalid $a |- iff qvalid a b c positive c $. $}
${ $v a b c d e f $. v33h226.0 $f term a $. v33h226.1 $f term b $. v33h226.2 $f term c $. v33h226.3 $f term d $. v33h226.4 $f term e $. v33h226.5 $f term f $. df-qeq $a |- iff qeq a b c d e f and positive c and positive f inteq * a f * b f * d c * e c $. $}
${ $v a b c d e f $. v33h227.0 $f term a $. v33h227.1 $f term b $. v33h227.2 $f term c $. v33h227.3 $f term d $. v33h227.4 $f term e $. v33h227.5 $f term f $. df-qle $a |- iff qle a b c d e f and positive c and positive f intle * a f * b f * d c * e c $. $}
${ $v a b c d e f $. v33h228.0 $f term a $. v33h228.1 $f term b $. v33h228.2 $f term c $. v33h228.3 $f term d $. v33h228.4 $f term e $. v33h228.5 $f term f $. df-qlt $a |- iff qlt a b c d e f and positive c and positive f intlt * a f * b f * d c * e c $. $}
${ $v a b c d e f g h i $. v33h229.0 $f term a $. v33h229.1 $f term b $. v33h229.2 $f term c $. v33h229.3 $f term d $. v33h229.4 $f term e $. v33h229.5 $f term f $. v33h229.6 $f term g $. v33h229.7 $f term h $. v33h229.8 $f term i $. df-qadd $a |- iff qadd a b c d e f g h i and qvalid a b c and qvalid d e f and qvalid g h i qeq g h i + * a f * d c + * b f * e c * c f $. $}
${ $v a b c d e f g h i $. v33h230.0 $f term a $. v33h230.1 $f term b $. v33h230.2 $f term c $. v33h230.3 $f term d $. v33h230.4 $f term e $. v33h230.5 $f term f $. v33h230.6 $f term g $. v33h230.7 $f term h $. v33h230.8 $f term i $. df-qmul $a |- iff qmul a b c d e f g h i and qvalid a b c and qvalid d e f and qvalid g h i qeq g h i + * a d * b e + * a e * b d * c f $. $}
${ $v a b c d e f $. v33h231.0 $f term a $. v33h231.1 $f term b $. v33h231.2 $f term c $. v33h231.3 $f term d $. v33h231.4 $f term e $. v33h231.5 $f term f $. df-qneg $a |- iff qneg a b c d e f qeq d e f b a c $. $}
${ $v a b c d e $. v33h232.0 $f term a $. v33h232.1 $f term b $. v33h232.2 $f term c $. v33h232.3 $f term d $. v33h232.4 $f term e $. df-qabs $a |- iff qabs a b c d e and positive e or and le b a qeq a b c d 0 e and le a b qeq b a c d 0 e $. $}
${ $v a b c d e f $. v33h233.0 $f term a $. v33h233.1 $f term b $. v33h233.2 $f term c $. v33h233.3 $f term d $. v33h233.4 $f term e $. v33h233.5 $f term f $. df-ratbetween $a |- iff ratbetween a b c d e f and ratle c d a b ratle a b e f $. $}
${ $v a b c d e f $. v33h234.0 $f term a $. v33h234.1 $f term b $. v33h234.2 $f term c $. v33h234.3 $f term d $. v33h234.4 $f term e $. v33h234.5 $f term f $. df-ratabsle $a |- iff ratabsle a b c d e f and positive b and positive d and positive f and le * f * a d + * f * c b * e * b d le * f * c b + * f * a d * e * b d $. $}
${ $v a b c d e f $. v33h235.0 $f term a $. v33h235.1 $f term b $. v33h235.2 $f term c $. v33h235.3 $f term d $. v33h235.4 $f term e $. v33h235.5 $f term f $. df-ratabslt $a |- iff ratabslt a b c d e f and positive b and positive d and positive f and < * f * a d + * f * c b * e * b d < * f * c b + * f * a d * e * b d $. $}
${ $v a b c $. v33h236.0 $f term a $. v33h236.1 $f term b $. v33h236.2 $f term c $. df-sqrtlower $a |- iff sqrtlower a b c and positive c < * b b * a * c c $. $}
${ $v a b c $. v33h237.0 $f term a $. v33h237.1 $f term b $. v33h237.2 $f term c $. df-sqrtupper $a |- iff sqrtupper a b c and positive c < * a * c c * b b $. $}
${ $v a b c d e $. v33h238.0 $f term a $. v33h238.1 $f term b $. v33h238.2 $f term c $. v33h238.3 $f term d $. v33h238.4 $f term e $. df-sqrtinterval $a |- iff sqrtinterval a b c d e and sqrtlower a b c sqrtupper a d e $. $}
${ $v a b c d x0 x1 $. v33h239.0 $f term a $. v33h239.1 $f term b $. v33h239.2 $f term c $. v33h239.3 $f term d $. v33h239.4 $f var x0 $. v33h239.5 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d d x0 $. $d d x1 $. $d x0 x1 $. df-nthrootlower $a |- iff nthrootlower a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 < x0 * a x1 $. $}
${ $v a b c d x0 x1 $. v33h240.0 $f term a $. v33h240.1 $f term b $. v33h240.2 $f term c $. v33h240.3 $f term d $. v33h240.4 $f var x0 $. v33h240.5 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d d x0 $. $d d x1 $. $d x0 x1 $. df-nthrootupper $a |- iff nthrootupper a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 < * a x1 x0 $. $}
${ $v a b c d x0 x1 $. v33h241.0 $f term a $. v33h241.1 $f term b $. v33h241.2 $f term c $. v33h241.3 $f term d $. v33h241.4 $f var x0 $. v33h241.5 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d d x0 $. $d d x1 $. $d x0 x1 $. df-nthrootexact $a |- iff nthrootexact a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 = x0 * a x1 $. $}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.0.v0 $f var v33v0 $.
record.0.v1 $f var v33v1 $.
record.0.v2 $f BINOP v33v2 $.
record.0.v3 $f term v33v3 $.
record.0.v4 $f term v33v4 $.
record.0.v5 $f term v33v5 $.
record.0.v6 $f term v33v6 $.
record.0.v7 $f term v33v7 $.
$d v33v6 v33v1 $.
$d v33v6 v33v0 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
record.0.h0 $e |- implies = v33v7 v33v7 and = v33v3 v33v5 = v33v4 v33v6 $.
record.0 $p |- forall v33v0 forall v33v1 = v33v2 v33v3 v33v4 v33v2 v33v5 v33v6 $=
  logbinopand record.0.v4 record.0.v6 binpred_equals wff_atom record.0.v3 record.0.v5 binpred_equals wff_atom wff_logbinop record.0.v0 quant_all record.0.v1 quant_all record.0.v3 record.0.v4 record.0.v2 tbinop record.0.v5 record.0.v6 record.0.v2 tbinop
  binpred_equals wff_atom wff_quant wff_quant record.0.v7 record.0.v7 binpred_equals wff_atom logbinopand record.0.v4 record.0.v6 binpred_equals wff_atom record.0.v3 record.0.v5 binpred_equals wff_atom wff_logbinop record.0.v7 eq-refl record.0.h0 ax-mp
  record.0.v0 logbinopand record.0.v4 record.0.v6 binpred_equals wff_atom record.0.v3 record.0.v5 binpred_equals wff_atom wff_logbinop record.0.v1 quant_all record.0.v3 record.0.v4 record.0.v2 tbinop record.0.v5 record.0.v6 record.0.v2 tbinop binpred_equals
  wff_atom wff_quant record.0.v1 logbinopand record.0.v4 record.0.v6 binpred_equals wff_atom record.0.v3 record.0.v5 binpred_equals wff_atom wff_logbinop record.0.v3 record.0.v4 record.0.v2 tbinop record.0.v5 record.0.v6 record.0.v2 tbinop binpred_equals
  wff_atom record.0.v3 record.0.v5 record.0.v4 record.0.v6 record.0.v2 eq-binop alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.1.v0 $f QUANT v33v0 $.
record.1.v1 $f var v33v1 $.
record.1.v2 $f wff v33v2 $.
record.1.v3 $f wff v33v3 $.
record.1.v4 $f wff v33v4 $.
record.1.v5 $f var v33v5 $.
$d v33v4 v33v1 $.
record.1.h0 $e |- v33v4 $.
record.1.h1 $e |- implies = 0 * v33v5 0 implies v33v4 iff v33v2 v33v3 $.
record.1 $p |- iff v33v0 v33v1 v33v2 v33v0 v33v1 v33v3 $=
  record.1.v4 logbinopiff record.1.v1 record.1.v0 record.1.v3 wff_quant record.1.v1 record.1.v0 record.1.v2 wff_quant wff_logbinop record.1.h0 record.1.v1 record.1.v0 record.1.v4 record.1.v2 record.1.v3 tzero record.1.v5 tvar tzero binop_times
  tbinop binpred_equals wff_atom logbinopimplies logbinopiff record.1.v3 record.1.v2 wff_logbinop record.1.v4 wff_logbinop record.1.v5 pa_ax5 record.1.h1 ax-mp alpha_1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.2.v0 $f var v33v0 $.
record.2.v1 $f term v33v1 $.
record.2.v2 $f QUANT v33v2 $.
record.2.v3 $f var v33v3 $.
record.2.v4 $f wff v33v4 $.
record.2.v5 $f wff v33v5 $.
record.2.v6 $f wff v33v6 $.
record.2.v7 $f wff v33v7 $.
record.2.v8 $f var v33v8 $.
$d v33v8 v33v7 $.
$d v33v8 v33v6 $.
$d v33v5 v33v0 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.2.h0 $e |- implies v33v6 v33v7 $.
record.2.h1 $e |- implies forall v33v8 implies implies v33v7 v33v6 iff v33v6 v33v7 iff v33v4 v33v5 $.
record.2 $p |- implies forall v33v0 implies = v33v0 v33v1 v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 $=
  record.2.v1 record.2.v0 record.2.v3 record.2.v2 record.2.v4 wff_quant record.2.v3 record.2.v2 record.2.v5 wff_quant record.2.v3 record.2.v2 record.2.v0 tvar record.2.v1 binpred_equals wff_atom record.2.v4 record.2.v5 logbinopiff record.2.v5 record.2.v4
  wff_logbinop logbinopimplies logbinopiff record.2.v5 record.2.v4 wff_logbinop record.2.v0 tvar record.2.v1 binpred_equals wff_atom wff_logbinop record.2.v8 quant_all logbinopimplies logbinopiff record.2.v7 record.2.v6 wff_logbinop logbinopimplies record.2.v6 record.2.v7
  wff_logbinop wff_logbinop wff_quant logbinopiff record.2.v5 record.2.v4 wff_logbinop logbinopimplies record.2.v7 record.2.v6 wff_logbinop record.2.v8 quant_all logbinopimplies logbinopiff record.2.v7 record.2.v6 wff_logbinop logbinopimplies record.2.v6 record.2.v7 wff_logbinop
  wff_logbinop wff_quant record.2.h0 record.2.v8 logbinopimplies record.2.v7 record.2.v6 wff_logbinop logbinopimplies logbinopiff record.2.v7 record.2.v6 wff_logbinop logbinopimplies record.2.v6 record.2.v7 wff_logbinop wff_logbinop record.2.v6 record.2.v7 bi3 alpha_2
  ax-mp record.2.h1 ax-mp logbinopiff record.2.v5 record.2.v4 wff_logbinop record.2.v0 tvar record.2.v1 binpred_equals wff_atom ax-1 ax-mp alpha_1 all_elim3
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.3.v0 $f var v33v0 $.
record.3.v1 $f var v33v1 $.
record.3.v2 $f QUANT v33v2 $.
record.3.v3 $f var v33v3 $.
record.3.v4 $f term v33v4 $.
record.3.v5 $f term v33v5 $.
record.3.v6 $f term v33v6 $.
record.3.v7 $f term v33v7 $.
record.3.v8 $f term v33v8 $.
record.3.v9 $f term v33v9 $.
record.3.v10 $f wff v33v10 $.
record.3.v11 $f wff v33v11 $.
$d v33v3 v33v10 $.
$d v33v3 v33v11 $.
$d v33v1 v33v10 $.
$d v33v1 v33v11 $.
$d v33v0 v33v10 $.
$d v33v0 v33v11 $.
record.3 $p |- forall v33v0 forall v33v1 iff v33v2 v33v3 intadd v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v2 v33v3 inteq v33v8 v33v9 + v33v4 v33v6 + v33v5 v33v7 $=
  logbinopimplies logbinopimplies record.3.v10 record.3.v11 wff_logbinop record.3.v10 wff_logbinop record.3.v0 quant_all record.3.v1 quant_all logbinopiff record.3.v3 record.3.v2 record.3.v8 record.3.v9 record.3.v4 record.3.v6 binop_plus tbinop record.3.v5 record.3.v7
  binop_plus tbinop wff_inteq wff_quant record.3.v3 record.3.v2 record.3.v4 record.3.v5 record.3.v6 record.3.v7 record.3.v8 record.3.v9 wff_intadd wff_quant wff_logbinop wff_quant wff_quant record.3.v10 record.3.v11 ax-1 record.3.v0 logbinopimplies
  logbinopimplies record.3.v10 record.3.v11 wff_logbinop record.3.v10 wff_logbinop record.3.v1 quant_all logbinopiff record.3.v3 record.3.v2 record.3.v8 record.3.v9 record.3.v4 record.3.v6 binop_plus tbinop record.3.v5 record.3.v7 binop_plus tbinop wff_inteq
  wff_quant record.3.v3 record.3.v2 record.3.v4 record.3.v5 record.3.v6 record.3.v7 record.3.v8 record.3.v9 wff_intadd wff_quant wff_logbinop wff_quant record.3.v1 logbinopimplies logbinopimplies record.3.v10 record.3.v11 wff_logbinop record.3.v10 wff_logbinop logbinopiff
  record.3.v3 record.3.v2 record.3.v8 record.3.v9 record.3.v4 record.3.v6 binop_plus tbinop record.3.v5 record.3.v7 binop_plus tbinop wff_inteq wff_quant record.3.v3 record.3.v2 record.3.v4 record.3.v5 record.3.v6 record.3.v7 record.3.v8 record.3.v9
  wff_intadd wff_quant wff_logbinop record.3.v3 record.3.v2 logbinopimplies logbinopimplies record.3.v10 record.3.v11 wff_logbinop record.3.v10 wff_logbinop record.3.v4 record.3.v5 record.3.v6 record.3.v7 record.3.v8 record.3.v9 wff_intadd record.3.v8 record.3.v9 record.3.v4
  record.3.v6 binop_plus tbinop record.3.v5 record.3.v7 binop_plus tbinop wff_inteq logbinopiff record.3.v8 record.3.v9 record.3.v4 record.3.v6 binop_plus tbinop record.3.v5 record.3.v7 binop_plus tbinop wff_inteq record.3.v4 record.3.v5
  record.3.v6 record.3.v7 record.3.v8 record.3.v9 wff_intadd wff_logbinop logbinopimplies logbinopiff record.3.v8 record.3.v9 record.3.v4 record.3.v6 binop_plus tbinop record.3.v5 record.3.v7 binop_plus tbinop wff_inteq record.3.v4 record.3.v5 record.3.v6
  record.3.v7 record.3.v8 record.3.v9 wff_intadd wff_logbinop logbinopimplies logbinopimplies record.3.v10 record.3.v11 wff_logbinop record.3.v10 wff_logbinop wff_logbinop record.3.v4 record.3.v5 record.3.v6 record.3.v7 record.3.v8 record.3.v9 df-intadd logbinopiff record.3.v8
  record.3.v9 record.3.v4 record.3.v6 binop_plus tbinop record.3.v5 record.3.v7 binop_plus tbinop wff_inteq record.3.v4 record.3.v5 record.3.v6 record.3.v7 record.3.v8 record.3.v9 wff_intadd wff_logbinop logbinopimplies logbinopimplies record.3.v10 record.3.v11
  wff_logbinop record.3.v10 wff_logbinop ax-1 ax-mp alpha_1 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.4.v0 $f var v33v0 $.
record.4.v1 $f QUANT v33v1 $.
record.4.v2 $f var v33v2 $.
record.4.v3 $f term v33v3 $.
record.4.v4 $f term v33v4 $.
record.4.v5 $f term v33v5 $.
record.4.v6 $f term v33v6 $.
record.4.v7 $f term v33v7 $.
record.4.v8 $f term v33v8 $.
record.4.v9 $f wff v33v9 $.
$d v33v9 v33v2 $.
$d v33v9 v33v0 $.
record.4.h0 $e |- v33v9 $.
record.4 $p |- forall v33v0 iff v33v1 v33v2 intadd v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v1 v33v2 inteq v33v7 v33v8 + v33v3 v33v5 + v33v4 v33v6 $=
  record.4.v9 record.4.v0 quant_all logbinopiff record.4.v2 record.4.v1 record.4.v7 record.4.v8 record.4.v3 record.4.v5 binop_plus tbinop record.4.v4 record.4.v6 binop_plus tbinop wff_inteq wff_quant record.4.v2 record.4.v1 record.4.v3 record.4.v4
  record.4.v5 record.4.v6 record.4.v7 record.4.v8 wff_intadd wff_quant wff_logbinop wff_quant record.4.h0 record.4.v0 record.4.v9 logbinopiff record.4.v2 record.4.v1 record.4.v7 record.4.v8 record.4.v3 record.4.v5 binop_plus tbinop record.4.v4 record.4.v6
  binop_plus tbinop wff_inteq wff_quant record.4.v2 record.4.v1 record.4.v3 record.4.v4 record.4.v5 record.4.v6 record.4.v7 record.4.v8 wff_intadd wff_quant wff_logbinop record.4.v2 record.4.v1 record.4.v9 record.4.v3 record.4.v4 record.4.v5 record.4.v6
  record.4.v7 record.4.v8 wff_intadd record.4.v7 record.4.v8 record.4.v3 record.4.v5 binop_plus tbinop record.4.v4 record.4.v6 binop_plus tbinop wff_inteq logbinopiff record.4.v7 record.4.v8 record.4.v3 record.4.v5 binop_plus tbinop record.4.v4
  record.4.v6 binop_plus tbinop wff_inteq record.4.v3 record.4.v4 record.4.v5 record.4.v6 record.4.v7 record.4.v8 wff_intadd wff_logbinop logbinopimplies logbinopiff record.4.v7 record.4.v8 record.4.v3 record.4.v5 binop_plus tbinop record.4.v4 record.4.v6
  binop_plus tbinop wff_inteq record.4.v3 record.4.v4 record.4.v5 record.4.v6 record.4.v7 record.4.v8 wff_intadd wff_logbinop record.4.v9 wff_logbinop record.4.v3 record.4.v4 record.4.v5 record.4.v6 record.4.v7 record.4.v8 df-intadd logbinopiff record.4.v7
  record.4.v8 record.4.v3 record.4.v5 binop_plus tbinop record.4.v4 record.4.v6 binop_plus tbinop wff_inteq record.4.v3 record.4.v4 record.4.v5 record.4.v6 record.4.v7 record.4.v8 wff_intadd wff_logbinop record.4.v9 ax-1 ax-mp alpha_1
  alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.5.v0 $f wff v33v0 $.
record.5.v1 $f var v33v1 $.
record.5.v2 $f term v33v2 $.
record.5.v3 $f term v33v3 $.
record.5.v4 $f term v33v4 $.
record.5.v5 $f term v33v5 $.
record.5.v6 $f term v33v6 $.
$d v33v6 v33v1 $.
$d v33v5 v33v1 $.
$d v33v4 v33v1 $.
$d v33v3 v33v1 $.
$d v33v2 v33v1 $.
record.5.h0 $e |- implies implies = v33v1 v33v2 implies seqat v33v3 v33v4 v33v5 v33v6 beta v33v3 v33v4 v33v5 v33v6 v33v0 $.
record.5 $p |- v33v0 $=
  logbinopimplies logbinopimplies record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_beta record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat wff_logbinop record.5.v1 tvar record.5.v2 binpred_equals wff_atom wff_logbinop record.5.v0 logbinopimplies record.5.v3
  record.5.v4 record.5.v5 record.5.v6 wff_beta record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat wff_logbinop logbinopimplies logbinopimplies record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_beta record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat
  wff_logbinop record.5.v1 tvar record.5.v2 binpred_equals wff_atom wff_logbinop logbinopiff record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_beta record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat wff_logbinop logbinopimplies record.5.v3 record.5.v4
  record.5.v5 record.5.v6 wff_beta record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat wff_logbinop record.5.v3 record.5.v4 record.5.v5 record.5.v6 df-seqat record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat record.5.v3 record.5.v4 record.5.v5
  record.5.v6 wff_beta bi1 ax-mp logbinopimplies record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_beta record.5.v3 record.5.v4 record.5.v5 record.5.v6 wff_seqat wff_logbinop record.5.v1 tvar record.5.v2 binpred_equals wff_atom ax-1
  ax-mp record.5.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.6.v0 $f var v33v0 $.
record.6.v1 $f var v33v1 $.
record.6.v2 $f term v33v2 $.
record.6.v3 $f wff v33v3 $.
record.6.v4 $f term v33v4 $.
record.6.v5 $f term v33v5 $.
record.6.v6 $f var v33v6 $.
record.6.v7 $f term v33v7 $.
record.6.v8 $f wff v33v8 $.
record.6.v9 $f term v33v9 $.
$d v33v9 v33v6 $.
$d v33v7 v33v6 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v1 $.
$d v33v4 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v1 $.
$d v33v1 v33v0 $.
record.6.h0 $e |- implies = v33v4 v33v5 v33v3 $.
record.6.h1 $e |- iff = v33v6 v33v7 iff v33v8 and = v33v4 v33v9 = v33v9 v33v5 $.
record.6.h2 $e |- forall v33v6 implies = v33v6 v33v7 v33v8 $.
record.6 $p |- forall v33v0 forall v33v1 implies = v33v1 v33v2 v33v3 $=
  record.6.v1 quant_all record.6.v3 wff_quant record.6.v0 quant_all record.6.v1 quant_all logbinopimplies record.6.v3 record.6.v1 tvar record.6.v2 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.6.v4 record.6.v5 binpred_equals wff_atom
  record.6.v1 quant_all record.6.v3 wff_quant logbinopand record.6.v9 record.6.v5 binpred_equals wff_atom record.6.v4 record.6.v9 binpred_equals wff_atom wff_logbinop record.6.v4 record.6.v5 binpred_equals wff_atom record.6.v6 quant_all logbinopimplies record.6.v8
  record.6.v6 tvar record.6.v7 binpred_equals wff_atom wff_logbinop wff_quant logbinopand record.6.v9 record.6.v5 binpred_equals wff_atom record.6.v4 record.6.v9 binpred_equals wff_atom wff_logbinop record.6.h2 record.6.v7 record.6.v6 record.6.v8 logbinopand
  record.6.v9 record.6.v5 binpred_equals wff_atom record.6.v4 record.6.v9 binpred_equals wff_atom wff_logbinop logbinopiff logbinopiff logbinopand record.6.v9 record.6.v5 binpred_equals wff_atom record.6.v4 record.6.v9 binpred_equals wff_atom wff_logbinop record.6.v8
  wff_logbinop record.6.v6 tvar record.6.v7 binpred_equals wff_atom wff_logbinop logbinopimplies logbinopiff logbinopand record.6.v9 record.6.v5 binpred_equals wff_atom record.6.v4 record.6.v9 binpred_equals wff_atom wff_logbinop record.6.v8 wff_logbinop record.6.v6
  tvar record.6.v7 binpred_equals wff_atom wff_logbinop record.6.h1 record.6.v6 tvar record.6.v7 binpred_equals wff_atom logbinopiff logbinopand record.6.v9 record.6.v5 binpred_equals wff_atom record.6.v4 record.6.v9 binpred_equals wff_atom wff_logbinop
  record.6.v8 wff_logbinop bi1 ax-mp all_elim3 ax-mp record.6.v4 record.6.v9 record.6.v5 eq-trans ax-mp record.6.v1 record.6.v4 record.6.v5 binpred_equals wff_atom record.6.v3 record.6.h0 alpha_2 ax-mp record.6.v0 record.6.v1
  quant_all record.6.v3 wff_quant record.6.v1 quant_all logbinopimplies record.6.v3 record.6.v1 tvar record.6.v2 binpred_equals wff_atom wff_logbinop wff_quant record.6.v2 record.6.v1 record.6.v3 all_elim alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.7.v0 $f wff v33v0 $.
record.7.v1 $f QUANT v33v1 $.
record.7.v2 $f var v33v2 $.
record.7.v3 $f QUANT v33v3 $.
record.7.v4 $f var v33v4 $.
record.7.v5 $f QUANT v33v5 $.
record.7.v6 $f var v33v6 $.
record.7.v7 $f term v33v7 $.
record.7.v8 $f var v33v8 $.
record.7.v9 $f wff v33v9 $.
record.7.v10 $f wff v33v10 $.
$d v33v8 v33v7 $.
$d v33v6 v33v9 $.
$d v33v6 v33v10 $.
$d v33v4 v33v9 $.
$d v33v4 v33v10 $.
$d v33v2 v33v9 $.
$d v33v2 v33v10 $.
record.7.h0 $e |- implies iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 squarefree v33v7 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 forall v33v8 implies divides * v33v8 v33v8 v33v7 = v33v8 S 0 v33v0 $.
record.7 $p |- v33v0 $=
  logbinopiff record.7.v2 record.7.v1 record.7.v4 record.7.v3 record.7.v6 record.7.v5 record.7.v8 quant_all logbinopimplies record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop
  record.7.v7 wff_divides wff_logbinop wff_quant wff_quant wff_quant wff_quant record.7.v2 record.7.v1 record.7.v4 record.7.v3 record.7.v6 record.7.v5 record.7.v7 wff_squarefree wff_quant wff_quant wff_quant wff_logbinop record.7.v0 logbinopimplies logbinopimplies
  record.7.v9 record.7.v10 wff_logbinop record.7.v9 wff_logbinop logbinopiff record.7.v2 record.7.v1 record.7.v4 record.7.v3 record.7.v6 record.7.v5 record.7.v8 quant_all logbinopimplies record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8
  tvar record.7.v8 tvar binop_times tbinop record.7.v7 wff_divides wff_logbinop wff_quant wff_quant wff_quant wff_quant record.7.v2 record.7.v1 record.7.v4 record.7.v3 record.7.v6 record.7.v5 record.7.v7 wff_squarefree wff_quant wff_quant
  wff_quant wff_logbinop record.7.v9 record.7.v10 ax-1 record.7.v2 record.7.v1 logbinopimplies logbinopimplies record.7.v9 record.7.v10 wff_logbinop record.7.v9 wff_logbinop record.7.v4 record.7.v3 record.7.v6 record.7.v5 record.7.v7 wff_squarefree wff_quant wff_quant
  record.7.v4 record.7.v3 record.7.v6 record.7.v5 record.7.v8 quant_all logbinopimplies record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop record.7.v7 wff_divides wff_logbinop
  wff_quant wff_quant wff_quant record.7.v4 record.7.v3 logbinopimplies logbinopimplies record.7.v9 record.7.v10 wff_logbinop record.7.v9 wff_logbinop record.7.v6 record.7.v5 record.7.v7 wff_squarefree wff_quant record.7.v6 record.7.v5 record.7.v8 quant_all logbinopimplies
  record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop record.7.v7 wff_divides wff_logbinop wff_quant wff_quant record.7.v6 record.7.v5 logbinopimplies logbinopimplies record.7.v9
  record.7.v10 wff_logbinop record.7.v9 wff_logbinop record.7.v7 wff_squarefree record.7.v8 quant_all logbinopimplies record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop record.7.v7
  wff_divides wff_logbinop wff_quant logbinopiff record.7.v8 quant_all logbinopimplies record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop record.7.v7 wff_divides wff_logbinop
  wff_quant record.7.v7 wff_squarefree wff_logbinop logbinopimplies logbinopiff record.7.v8 quant_all logbinopimplies record.7.v8 tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop record.7.v7
  wff_divides wff_logbinop wff_quant record.7.v7 wff_squarefree wff_logbinop logbinopimplies logbinopimplies record.7.v9 record.7.v10 wff_logbinop record.7.v9 wff_logbinop wff_logbinop record.7.v7 record.7.v8 df-squarefree logbinopiff record.7.v8 quant_all logbinopimplies record.7.v8
  tvar tzero tsucc binpred_equals wff_atom record.7.v8 tvar record.7.v8 tvar binop_times tbinop record.7.v7 wff_divides wff_logbinop wff_quant record.7.v7 wff_squarefree wff_logbinop logbinopimplies logbinopimplies record.7.v9 record.7.v10
  wff_logbinop record.7.v9 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_1 ax-mp record.7.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.8.v0 $f wff v33v0 $.
record.8.v1 $f term v33v1 $.
record.8.v2 $f term v33v2 $.
record.8.v3 $f wff v33v3 $.
record.8.v4 $f wff v33v4 $.
record.8.v5 $f term v33v5 $.
record.8.h0 $e |- implies = v33v1 v33v2 v33v0 $.
record.8.h1 $e |- implies not v33v3 not v33v4 $.
record.8.h2 $e |- implies implies v33v4 v33v3 and = v33v1 v33v5 = v33v5 v33v2 $.
record.8 $p |- v33v0 $=
  record.8.v1 record.8.v2 binpred_equals wff_atom record.8.v0 logbinopand record.8.v5 record.8.v2 binpred_equals wff_atom record.8.v1 record.8.v5 binpred_equals wff_atom wff_logbinop record.8.v1 record.8.v2 binpred_equals wff_atom logbinopimplies record.8.v3 record.8.v4
  wff_logbinop logbinopand record.8.v5 record.8.v2 binpred_equals wff_atom record.8.v1 record.8.v5 binpred_equals wff_atom wff_logbinop logbinopimplies record.8.v4 wff_not record.8.v3 wff_not wff_logbinop logbinopimplies record.8.v3 record.8.v4 wff_logbinop record.8.h1
  record.8.v3 record.8.v4 ax-3 ax-mp record.8.h2 ax-mp record.8.v1 record.8.v5 record.8.v2 eq-trans ax-mp record.8.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.9.v0 $f var v33v0 $.
record.9.v1 $f QUANT v33v1 $.
record.9.v2 $f var v33v2 $.
record.9.v3 $f QUANT v33v3 $.
record.9.v4 $f var v33v4 $.
record.9.v5 $f QUANT v33v5 $.
record.9.v6 $f var v33v6 $.
record.9.v7 $f term v33v7 $.
record.9.v8 $f term v33v8 $.
record.9.v9 $f term v33v9 $.
record.9.v10 $f wff v33v10 $.
record.9.v11 $f wff v33v11 $.
$d v33v6 v33v10 $.
$d v33v6 v33v11 $.
$d v33v4 v33v10 $.
$d v33v4 v33v11 $.
$d v33v2 v33v10 $.
$d v33v2 v33v11 $.
$d v33v0 v33v10 $.
$d v33v0 v33v11 $.
record.9 $p |- forall v33v0 iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 between v33v7 v33v8 v33v9 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 and le v33v7 v33v8 le v33v8 v33v9 $=
  logbinopimplies logbinopimplies record.9.v10 record.9.v11 wff_logbinop record.9.v10 wff_logbinop record.9.v0 quant_all logbinopiff record.9.v2 record.9.v1 record.9.v4 record.9.v3 record.9.v6 record.9.v5 logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8
  wff_le wff_logbinop wff_quant wff_quant wff_quant record.9.v2 record.9.v1 record.9.v4 record.9.v3 record.9.v6 record.9.v5 record.9.v7 record.9.v8 record.9.v9 wff_between wff_quant wff_quant wff_quant wff_logbinop wff_quant record.9.v10 record.9.v11
  ax-1 record.9.v0 logbinopimplies logbinopimplies record.9.v10 record.9.v11 wff_logbinop record.9.v10 wff_logbinop logbinopiff record.9.v2 record.9.v1 record.9.v4 record.9.v3 record.9.v6 record.9.v5 logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8
  wff_le wff_logbinop wff_quant wff_quant wff_quant record.9.v2 record.9.v1 record.9.v4 record.9.v3 record.9.v6 record.9.v5 record.9.v7 record.9.v8 record.9.v9 wff_between wff_quant wff_quant wff_quant wff_logbinop record.9.v2 record.9.v1 logbinopimplies
  logbinopimplies record.9.v10 record.9.v11 wff_logbinop record.9.v10 wff_logbinop record.9.v4 record.9.v3 record.9.v6 record.9.v5 record.9.v7 record.9.v8 record.9.v9 wff_between wff_quant wff_quant record.9.v4 record.9.v3 record.9.v6 record.9.v5 logbinopand record.9.v8
  record.9.v9 wff_le record.9.v7 record.9.v8 wff_le wff_logbinop wff_quant wff_quant record.9.v4 record.9.v3 logbinopimplies logbinopimplies record.9.v10 record.9.v11 wff_logbinop record.9.v10 wff_logbinop record.9.v6 record.9.v5 record.9.v7 record.9.v8 record.9.v9
  wff_between wff_quant record.9.v6 record.9.v5 logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8 wff_le wff_logbinop wff_quant record.9.v6 record.9.v5 logbinopimplies logbinopimplies record.9.v10 record.9.v11 wff_logbinop record.9.v10 wff_logbinop
  record.9.v7 record.9.v8 record.9.v9 wff_between logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8 wff_le wff_logbinop logbinopiff logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8 wff_le wff_logbinop record.9.v7
  record.9.v8 record.9.v9 wff_between wff_logbinop logbinopimplies logbinopiff logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8 wff_le wff_logbinop record.9.v7 record.9.v8 record.9.v9 wff_between wff_logbinop logbinopimplies logbinopimplies record.9.v10
  record.9.v11 wff_logbinop record.9.v10 wff_logbinop wff_logbinop record.9.v7 record.9.v8 record.9.v9 df-between logbinopiff logbinopand record.9.v8 record.9.v9 wff_le record.9.v7 record.9.v8 wff_le wff_logbinop record.9.v7 record.9.v8 record.9.v9 wff_between
  wff_logbinop logbinopimplies logbinopimplies record.9.v10 record.9.v11 wff_logbinop record.9.v10 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.10.v0 $f wff v33v0 $.
record.10.v1 $f var v33v1 $.
record.10.v2 $f term v33v2 $.
record.10.v3 $f var v33v3 $.
record.10.v4 $f wff v33v4 $.
record.10.v5 $f wff v33v5 $.
$d v33v5 v33v3 $.
$d v33v5 v33v1 $.
$d v33v4 v33v3 $.
$d v33v4 v33v1 $.
$d v33v3 v33v1 $.
$d v33v2 v33v1 $.
$d v33v1 v33v0 $.
record.10.h0 $e |- implies = v33v1 v33v2 iff forall v33v3 implies v33v4 v33v5 v33v0 $.
record.10.h1 $e |- iff v33v5 v33v4 $.
record.10 $p |- v33v0 $=
  record.10.v1 quant_all logbinopimplies record.10.v3 quant_all logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant record.10.v1 tvar record.10.v2 binpred_equals wff_atom wff_logbinop wff_quant record.10.v0 record.10.v1 quant_all record.10.v3 quant_all
  logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant wff_quant record.10.v1 quant_all logbinopimplies record.10.v3 quant_all logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant record.10.v1 tvar record.10.v2 binpred_equals wff_atom wff_logbinop
  wff_quant logbinopiff record.10.v4 record.10.v5 wff_logbinop record.10.v1 quant_all record.10.v3 quant_all logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant wff_quant record.10.h1 record.10.v1 logbinopiff record.10.v4 record.10.v5 wff_logbinop record.10.v3
  quant_all logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant record.10.v3 logbinopiff record.10.v4 record.10.v5 wff_logbinop logbinopimplies record.10.v5 record.10.v4 wff_logbinop record.10.v5 record.10.v4 bi2 alpha_2 alpha_2 ax-mp record.10.v2
  record.10.v1 record.10.v3 quant_all logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant all_elim ax-mp record.10.v2 record.10.v1 record.10.v3 quant_all logbinopimplies record.10.v5 record.10.v4 wff_logbinop wff_quant record.10.v0 record.10.h0 all_elim3
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.11.v0 $f var v33v0 $.
record.11.v1 $f var v33v1 $.
record.11.v2 $f wff v33v2 $.
record.11.v3 $f var v33v3 $.
record.11.v4 $f var v33v4 $.
record.11.v5 $f var v33v5 $.
record.11.v6 $f var v33v6 $.
record.11.v7 $f term v33v7 $.
record.11.v8 $f term v33v8 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v8 v33v4 $.
$d v33v8 v33v3 $.
$d v33v8 v33v1 $.
$d v33v8 v33v0 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v7 v33v3 $.
$d v33v7 v33v1 $.
$d v33v7 v33v0 $.
$d v33v6 v33v0 $.
$d v33v5 v33v0 $.
$d v33v4 v33v0 $.
$d v33v3 v33v0 $.
$d v33v1 v33v0 $.
record.11.h0 $e |- = v33v8 v33v7 $.
record.11 $p |- forall v33v0 forall v33v1 implies v33v2 forall v33v3 forall v33v4 forall v33v5 forall v33v6 = v33v7 v33v8 $=
  record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v0 quant_all record.11.v1 quant_all logbinopimplies record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant
  wff_quant wff_quant wff_quant record.11.v2 wff_logbinop wff_quant wff_quant record.11.h0 record.11.v0 record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v1 quant_all logbinopimplies record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all
  record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant record.11.v2 wff_logbinop wff_quant record.11.v1 record.11.v8 record.11.v7 binpred_equals wff_atom logbinopimplies record.11.v3 quant_all record.11.v4
  quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant record.11.v2 wff_logbinop logbinopimplies record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all
  record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant record.11.v2 wff_logbinop logbinopimplies logbinopimplies record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all
  record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant record.11.v2 wff_logbinop record.11.v8 record.11.v7 binpred_equals wff_atom wff_logbinop record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6
  quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant logbinopimplies record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom
  wff_quant wff_quant wff_quant wff_quant record.11.v2 wff_logbinop record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom
  wff_quant wff_quant wff_quant wff_quant record.11.h0 record.11.v3 record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant
  wff_quant record.11.v4 record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant record.11.v5 record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v6
  quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant record.11.v6 record.11.v8 record.11.v7 binpred_equals wff_atom record.11.v7 record.11.v8 binpred_equals wff_atom record.11.v8 record.11.v7 eq-sym alpha_2 alpha_2 alpha_2 alpha_2
  ax-mp record.11.v3 quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant record.11.v2 ax-1 ax-mp logbinopimplies record.11.v3
  quant_all record.11.v4 quant_all record.11.v5 quant_all record.11.v6 quant_all record.11.v7 record.11.v8 binpred_equals wff_atom wff_quant wff_quant wff_quant wff_quant record.11.v2 wff_logbinop record.11.v8 record.11.v7 binpred_equals wff_atom ax-1
  ax-mp alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.12.v0 $f wff v33v0 $.
record.12.v1 $f var v33v1 $.
record.12.v2 $f QUANT v33v2 $.
record.12.v3 $f var v33v3 $.
record.12.v4 $f wff v33v4 $.
record.12.v5 $f wff v33v5 $.
record.12.v6 $f wff v33v6 $.
record.12.v7 $f wff v33v7 $.
record.12.v8 $f var v33v8 $.
record.12.v9 $f var v33v9 $.
record.12.v10 $f BINPRED v33v10 $.
record.12.v11 $f term v33v11 $.
$d v33v11 v33v9 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v8 v33v7 $.
$d v33v8 v33v6 $.
$d v33v3 v33v0 $.
$d v33v1 v33v0 $.
record.12.h0 $e |- implies v33v6 v33v7 $.
record.12.h1 $e |- implies forall v33v8 forall v33v9 implies v33v10 v33v9 v33v11 implies implies v33v7 v33v6 iff v33v6 v33v7 implies v33v0 iff v33v4 v33v5 $.
record.12 $p |- implies v33v0 forall v33v1 iff v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 $=
  record.12.v1 record.12.v0 logbinopiff record.12.v3 record.12.v2 record.12.v5 wff_quant record.12.v3 record.12.v2 record.12.v4 wff_quant wff_logbinop record.12.v3 record.12.v2 record.12.v0 record.12.v4 record.12.v5 record.12.v8 quant_all record.12.v9 quant_all logbinopimplies
  logbinopimplies logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.v9 tvar record.12.v11 record.12.v10 wff_atom wff_logbinop wff_quant wff_quant logbinopimplies logbinopiff record.12.v5 record.12.v4
  wff_logbinop record.12.v0 wff_logbinop logbinopimplies logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.v8 quant_all record.12.v9 quant_all logbinopimplies logbinopimplies logbinopiff record.12.v7 record.12.v6
  wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.v9 tvar record.12.v11 record.12.v10 wff_atom wff_logbinop wff_quant wff_quant logbinopimplies record.12.v7 record.12.v6 wff_logbinop logbinopimplies logbinopiff record.12.v7 record.12.v6
  wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.h0 record.12.v6 record.12.v7 bi3 ax-mp record.12.v8 logbinopimplies logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop
  record.12.v9 quant_all logbinopimplies logbinopimplies logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.v9 tvar record.12.v11 record.12.v10 wff_atom wff_logbinop wff_quant record.12.v9 logbinopimplies
  logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.v9 tvar
  record.12.v11 record.12.v10 wff_atom wff_logbinop logbinopimplies logbinopiff record.12.v7 record.12.v6 wff_logbinop logbinopimplies record.12.v6 record.12.v7 wff_logbinop wff_logbinop record.12.v9 tvar record.12.v11 record.12.v10 wff_atom ax-1 alpha_2 alpha_2
  ax-mp record.12.h1 ax-mp alpha_1 alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.13.v0 $f var v33v0 $.
record.13.v1 $f wff v33v1 $.
record.13.v2 $f var v33v2 $.
record.13.v3 $f term v33v3 $.
record.13.v4 $f var v33v4 $.
record.13.v5 $f term v33v5 $.
record.13.v6 $f wff v33v6 $.
$d v33v6 v33v2 $.
$d v33v6 v33v0 $.
$d v33v5 v33v4 $.
$d v33v5 v33v0 $.
$d v33v4 v33v2 $.
$d v33v4 v33v0 $.
$d v33v3 v33v2 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
record.13.h0 $e |- implies implies = v33v2 v33v3 forall v33v4 implies = v33v4 v33v5 v33v6 v33v1 $.
record.13.h1 $e |- forall v33v4 v33v6 $.
record.13 $p |- forall v33v0 v33v1 $=
  logbinopimplies record.13.v4 quant_all logbinopimplies record.13.v6 record.13.v4 tvar record.13.v5 binpred_equals wff_atom wff_logbinop wff_quant record.13.v2 tvar record.13.v3 binpred_equals wff_atom wff_logbinop record.13.v0 quant_all record.13.v1 wff_quant
  record.13.v4 quant_all logbinopimplies record.13.v6 record.13.v4 tvar record.13.v5 binpred_equals wff_atom wff_logbinop wff_quant logbinopimplies record.13.v4 quant_all logbinopimplies record.13.v6 record.13.v4 tvar record.13.v5 binpred_equals wff_atom wff_logbinop
  wff_quant record.13.v2 tvar record.13.v3 binpred_equals wff_atom wff_logbinop record.13.v4 quant_all record.13.v6 wff_quant record.13.v4 quant_all logbinopimplies record.13.v6 record.13.v4 tvar record.13.v5 binpred_equals wff_atom wff_logbinop wff_quant
  record.13.h1 record.13.v5 record.13.v4 record.13.v6 all_elim ax-mp record.13.v4 quant_all logbinopimplies record.13.v6 record.13.v4 tvar record.13.v5 binpred_equals wff_atom wff_logbinop wff_quant record.13.v2 tvar record.13.v3 binpred_equals wff_atom
  ax-1 ax-mp record.13.v0 logbinopimplies record.13.v4 quant_all logbinopimplies record.13.v6 record.13.v4 tvar record.13.v5 binpred_equals wff_atom wff_logbinop wff_quant record.13.v2 tvar record.13.v3 binpred_equals wff_atom wff_logbinop record.13.v1
  record.13.h0 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.14.v0 $f var v33v0 $.
record.14.v1 $f var v33v1 $.
record.14.v2 $f term v33v2 $.
record.14.v3 $f term v33v3 $.
record.14.v4 $f wff v33v4 $.
record.14.v5 $f var v33v5 $.
record.14.v6 $f term v33v6 $.
record.14.v7 $f term v33v7 $.
record.14.v8 $f term v33v8 $.
record.14.v9 $f term v33v9 $.
$d v33v9 v33v5 $.
$d v33v8 v33v1 $.
$d v33v8 v33v0 $.
$d v33v7 v33v5 $.
$d v33v6 v33v5 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
record.14.h0 $e |- v33v4 $.
record.14.h1 $e |- implies forall v33v5 = v33v6 v33v7 and = v33v2 v33v8 = v33v8 v33v3 $.
record.14.h2 $e |- iff and = v33v6 v33v9 = v33v9 v33v7 v33v4 $.
record.14 $p |- forall v33v0 forall v33v1 = v33v2 v33v3 $=
  logbinopand record.14.v8 record.14.v3 binpred_equals wff_atom record.14.v2 record.14.v8 binpred_equals wff_atom wff_logbinop record.14.v0 quant_all record.14.v1 quant_all record.14.v2 record.14.v3 binpred_equals wff_atom wff_quant wff_quant record.14.v5 quant_all
  record.14.v6 record.14.v7 binpred_equals wff_atom wff_quant logbinopand record.14.v8 record.14.v3 binpred_equals wff_atom record.14.v2 record.14.v8 binpred_equals wff_atom wff_logbinop logbinopand record.14.v9 record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9
  binpred_equals wff_atom wff_logbinop record.14.v5 quant_all record.14.v6 record.14.v7 binpred_equals wff_atom wff_quant record.14.v4 logbinopand record.14.v9 record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9 binpred_equals wff_atom wff_logbinop record.14.h0
  logbinopiff record.14.v4 logbinopand record.14.v9 record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9 binpred_equals wff_atom wff_logbinop wff_logbinop logbinopimplies logbinopand record.14.v9 record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9 binpred_equals
  wff_atom wff_logbinop record.14.v4 wff_logbinop record.14.h2 logbinopand record.14.v9 record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9 binpred_equals wff_atom wff_logbinop record.14.v4 bi2 ax-mp ax-mp record.14.v5 logbinopand record.14.v9
  record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9 binpred_equals wff_atom wff_logbinop record.14.v6 record.14.v7 binpred_equals wff_atom record.14.v6 record.14.v9 record.14.v7 eq-trans alpha_2 ax-mp record.14.h1 ax-mp record.14.v0 logbinopand
  record.14.v8 record.14.v3 binpred_equals wff_atom record.14.v2 record.14.v8 binpred_equals wff_atom wff_logbinop record.14.v1 quant_all record.14.v2 record.14.v3 binpred_equals wff_atom wff_quant record.14.v1 logbinopand record.14.v8 record.14.v3 binpred_equals wff_atom
  record.14.v2 record.14.v8 binpred_equals wff_atom wff_logbinop record.14.v2 record.14.v3 binpred_equals wff_atom record.14.v2 record.14.v8 record.14.v3 eq-trans alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.15.v0 $f wff v33v0 $.
record.15.v1 $f wff v33v1 $.
record.15.v2 $f var v33v2 $.
record.15.v3 $f term v33v3 $.
record.15.v4 $f wff v33v4 $.
$d v33v3 v33v2 $.
$d v33v2 v33v0 $.
record.15.h0 $e |- v33v1 $.
record.15.h1 $e |- implies v33v1 forall v33v2 implies = v33v2 v33v3 v33v4 $.
record.15.h2 $e |- implies forall v33v2 implies = v33v2 v33v3 v33v4 iff v33v4 v33v0 $.
record.15 $p |- v33v0 $=
  record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant record.15.v0 record.15.v1 record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom
  wff_logbinop wff_quant record.15.h0 record.15.h1 ax-mp record.15.v3 record.15.v2 record.15.v4 record.15.v0 logbinopimplies record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant record.15.v2
  tvar record.15.v3 binpred_equals wff_atom wff_logbinop logbinopimplies logbinopiff record.15.v0 record.15.v4 wff_logbinop record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar
  record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant logbinopimplies record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant record.15.v2 tvar record.15.v3 binpred_equals wff_atom
  wff_logbinop record.15.v1 record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant record.15.h0 record.15.h1 ax-mp record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar
  record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant record.15.v2 tvar record.15.v3 binpred_equals wff_atom ax-1 ax-mp logbinopimplies logbinopimplies logbinopiff record.15.v0 record.15.v4 wff_logbinop record.15.v2 quant_all logbinopimplies record.15.v4
  record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant wff_logbinop record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop logbinopimplies logbinopimplies logbinopiff record.15.v0 record.15.v4 wff_logbinop record.15.v2 tvar
  record.15.v3 binpred_equals wff_atom wff_logbinop logbinopimplies record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop
  wff_logbinop logbinopimplies logbinopiff record.15.v0 record.15.v4 wff_logbinop record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant wff_logbinop logbinopimplies logbinopimplies logbinopiff record.15.v0
  record.15.v4 wff_logbinop record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant wff_logbinop record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop record.15.h2 logbinopimplies
  logbinopiff record.15.v0 record.15.v4 wff_logbinop record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant wff_logbinop record.15.v2 tvar record.15.v3 binpred_equals wff_atom ax-1
  ax-mp record.15.v2 tvar record.15.v3 binpred_equals wff_atom record.15.v2 quant_all logbinopimplies record.15.v4 record.15.v2 tvar record.15.v3 binpred_equals wff_atom wff_logbinop wff_quant logbinopiff record.15.v0 record.15.v4 wff_logbinop ax-2
  ax-mp ax-mp all_elim3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.16.v0 $f QUANT v33v0 $.
record.16.v1 $f var v33v1 $.
record.16.v2 $f wff v33v2 $.
record.16.v3 $f term v33v3 $.
record.16.v4 $f term v33v4 $.
record.16.v5 $f var v33v5 $.
record.16.v6 $f term v33v6 $.
record.16.v7 $f wff v33v7 $.
record.16.v8 $f term v33v8 $.
record.16.v9 $f term v33v9 $.
record.16.v10 $f term v33v10 $.
record.16.v11 $f term v33v11 $.
$d v33v6 v33v5 $.
$d v33v6 v33v1 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
record.16.h0 $e |- implies implies implies = v33v3 v33v4 = v33v4 v33v3 iff = v33v4 v33v3 = v33v3 v33v4 forall v33v5 implies = v33v5 v33v6 v33v0 v33v1 v33v7 $.
record.16.h1 $e |- implies iff seqat v33v8 v33v9 v33v10 v33v11 beta v33v8 v33v9 v33v10 v33v11 implies = v33v5 v33v6 iff v33v7 v33v2 $.
record.16 $p |- v33v0 v33v1 v33v2 $=
  record.16.v5 quant_all logbinopimplies record.16.v1 record.16.v0 record.16.v7 wff_quant record.16.v5 tvar record.16.v6 binpred_equals wff_atom wff_logbinop wff_quant record.16.v1 record.16.v0 record.16.v2 wff_quant logbinopimplies logbinopiff record.16.v3 record.16.v4
  binpred_equals wff_atom record.16.v4 record.16.v3 binpred_equals wff_atom wff_logbinop logbinopimplies record.16.v4 record.16.v3 binpred_equals wff_atom record.16.v3 record.16.v4 binpred_equals wff_atom wff_logbinop wff_logbinop record.16.v5 quant_all logbinopimplies record.16.v1
  record.16.v0 record.16.v7 wff_quant record.16.v5 tvar record.16.v6 binpred_equals wff_atom wff_logbinop wff_quant logbinopimplies record.16.v3 record.16.v4 binpred_equals wff_atom record.16.v4 record.16.v3 binpred_equals wff_atom wff_logbinop logbinopimplies logbinopiff
  record.16.v3 record.16.v4 binpred_equals wff_atom record.16.v4 record.16.v3 binpred_equals wff_atom wff_logbinop logbinopimplies record.16.v4 record.16.v3 binpred_equals wff_atom record.16.v3 record.16.v4 binpred_equals wff_atom wff_logbinop wff_logbinop record.16.v4 record.16.v3
  eq-sym record.16.v4 record.16.v3 binpred_equals wff_atom record.16.v3 record.16.v4 binpred_equals wff_atom bi3 ax-mp record.16.h0 ax-mp record.16.v6 record.16.v5 record.16.v1 record.16.v0 record.16.v7 wff_quant record.16.v1 record.16.v0 record.16.v2
  wff_quant record.16.v1 record.16.v0 record.16.v5 tvar record.16.v6 binpred_equals wff_atom record.16.v7 record.16.v2 logbinopiff record.16.v8 record.16.v9 record.16.v10 record.16.v11 wff_beta record.16.v8 record.16.v9 record.16.v10 record.16.v11 wff_seqat wff_logbinop
  logbinopimplies logbinopiff record.16.v2 record.16.v7 wff_logbinop record.16.v5 tvar record.16.v6 binpred_equals wff_atom wff_logbinop record.16.v8 record.16.v9 record.16.v10 record.16.v11 df-seqat record.16.h1 ax-mp alpha_1 all_elim3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.17.v0 $f term v33v0 $.
record.17.v1 $f term v33v1 $.
record.17.v2 $f term v33v2 $.
record.17.v3 $f term v33v3 $.
record.17.v4 $f term v33v4 $.
record.17.v5 $f term v33v5 $.
record.17.v6 $f wff v33v6 $.
record.17.v7 $f wff v33v7 $.
record.17.v8 $f term v33v8 $.
record.17.v9 $f term v33v9 $.
record.17.v10 $f term v33v10 $.
record.17.v11 $f term v33v11 $.
record.17.h0 $e |- implies implies v33v6 v33v7 implies iff seqat v33v8 v33v9 v33v10 v33v11 beta v33v8 v33v9 v33v10 v33v11 qeq v33v3 v33v4 v33v5 v33v1 v33v0 v33v2 $.
record.17.h1 $e |- iff v33v6 v33v7 $.
record.17 $p |- qneg v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $=
  record.17.v3 record.17.v4 record.17.v5 record.17.v1 record.17.v0 record.17.v2 wff_qeq record.17.v0 record.17.v1 record.17.v2 record.17.v3 record.17.v4 record.17.v5 wff_qneg logbinopiff record.17.v8 record.17.v9 record.17.v10 record.17.v11 wff_beta record.17.v8 record.17.v9
  record.17.v10 record.17.v11 wff_seqat wff_logbinop record.17.v3 record.17.v4 record.17.v5 record.17.v1 record.17.v0 record.17.v2 wff_qeq record.17.v8 record.17.v9 record.17.v10 record.17.v11 df-seqat logbinopimplies record.17.v7 record.17.v6 wff_logbinop logbinopimplies record.17.v3
  record.17.v4 record.17.v5 record.17.v1 record.17.v0 record.17.v2 wff_qeq logbinopiff record.17.v8 record.17.v9 record.17.v10 record.17.v11 wff_beta record.17.v8 record.17.v9 record.17.v10 record.17.v11 wff_seqat wff_logbinop wff_logbinop logbinopiff record.17.v7 record.17.v6
  wff_logbinop logbinopimplies record.17.v7 record.17.v6 wff_logbinop record.17.h1 record.17.v6 record.17.v7 bi1 ax-mp record.17.h0 ax-mp ax-mp logbinopiff record.17.v3 record.17.v4 record.17.v5 record.17.v1 record.17.v0 record.17.v2 wff_qeq record.17.v0
  record.17.v1 record.17.v2 record.17.v3 record.17.v4 record.17.v5 wff_qneg wff_logbinop logbinopimplies record.17.v0 record.17.v1 record.17.v2 record.17.v3 record.17.v4 record.17.v5 wff_qneg record.17.v3 record.17.v4 record.17.v5 record.17.v1 record.17.v0 record.17.v2 wff_qeq
  wff_logbinop record.17.v0 record.17.v1 record.17.v2 record.17.v3 record.17.v4 record.17.v5 df-qneg record.17.v0 record.17.v1 record.17.v2 record.17.v3 record.17.v4 record.17.v5 wff_qneg record.17.v3 record.17.v4 record.17.v5 record.17.v1 record.17.v0 record.17.v2 wff_qeq
  bi2 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.18.v0 $f wff v33v0 $.
record.18.v1 $f wff v33v1 $.
record.18.v2 $f wff v33v2 $.
record.18.v3 $f wff v33v3 $.
record.18.v4 $f wff v33v4 $.
record.18.v5 $f QUANT v33v5 $.
record.18.v6 $f var v33v6 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
record.18.h0 $e |- implies v33v1 v33v2 $.
record.18.h1 $e |- implies implies v33v3 v33v4 v33v4 $.
record.18.h2 $e |- implies implies implies v33v2 v33v1 iff v33v5 v33v6 v33v1 v33v5 v33v6 v33v2 implies iff v33v4 implies v33v3 v33v4 v33v0 $.
record.18 $p |- v33v0 $=
  logbinopiff logbinopimplies record.18.v4 record.18.v3 wff_logbinop record.18.v4 wff_logbinop record.18.v0 logbinopimplies record.18.v4 logbinopimplies record.18.v4 record.18.v3 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.18.v4 record.18.v3 wff_logbinop record.18.v4 wff_logbinop
  record.18.h1 logbinopimplies logbinopimplies record.18.v4 record.18.v3 wff_logbinop record.18.v4 wff_logbinop logbinopimplies logbinopiff logbinopimplies record.18.v4 record.18.v3 wff_logbinop record.18.v4 wff_logbinop logbinopimplies record.18.v4 logbinopimplies record.18.v4 record.18.v3 wff_logbinop
  wff_logbinop wff_logbinop record.18.v4 record.18.v3 ax-1 record.18.v4 logbinopimplies record.18.v4 record.18.v3 wff_logbinop bi3 ax-mp ax-mp logbinopimplies logbinopiff record.18.v6 record.18.v5 record.18.v2 wff_quant record.18.v6 record.18.v5 record.18.v1
  wff_quant wff_logbinop logbinopimplies record.18.v1 record.18.v2 wff_logbinop wff_logbinop logbinopimplies record.18.v0 logbinopiff logbinopimplies record.18.v4 record.18.v3 wff_logbinop record.18.v4 wff_logbinop wff_logbinop record.18.v6 record.18.v5 logbinopimplies record.18.v1 record.18.v2
  wff_logbinop record.18.v1 record.18.v2 logbinopimplies record.18.v2 record.18.v1 wff_logbinop logbinopimplies logbinopiff record.18.v2 record.18.v1 wff_logbinop logbinopimplies record.18.v1 record.18.v2 wff_logbinop wff_logbinop record.18.h0 record.18.v1 record.18.v2 bi3 ax-mp
  alpha_1 record.18.h2 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.19.v0 $f var v33v0 $.
record.19.v1 $f var v33v1 $.
record.19.v2 $f var v33v2 $.
record.19.v3 $f wff v33v3 $.
record.19.v4 $f var v33v4 $.
record.19.v5 $f var v33v5 $.
record.19.v6 $f term v33v6 $.
record.19.v7 $f wff v33v7 $.
record.19.v8 $f wff v33v8 $.
record.19.v9 $f wff v33v9 $.
record.19.v10 $f wff v33v10 $.
$d v33v7 v33v4 $.
$d v33v7 v33v2 $.
$d v33v7 v33v1 $.
$d v33v7 v33v0 $.
$d v33v6 v33v5 $.
$d v33v6 v33v1 $.
$d v33v6 v33v0 $.
$d v33v5 v33v4 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
$d v33v2 v33v9 $.
$d v33v2 v33v10 $.
$d v33v1 v33v9 $.
$d v33v1 v33v10 $.
$d v33v0 v33v9 $.
$d v33v0 v33v10 $.
record.19.h0 $e |- v33v8 $.
record.19.h1 $e |- implies v33v8 forall v33v5 v33v7 $.
record.19 $p |- forall v33v0 forall v33v1 forall v33v2 implies v33v3 forall v33v4 forall v33v5 implies = v33v5 v33v6 v33v7 $=
  logbinopimplies logbinopimplies record.19.v9 record.19.v10 wff_logbinop record.19.v9 wff_logbinop record.19.v0 quant_all record.19.v1 quant_all record.19.v2 quant_all logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar
  record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop wff_quant wff_quant wff_quant record.19.v9 record.19.v10 ax-1 record.19.v0 logbinopimplies logbinopimplies record.19.v9 record.19.v10 wff_logbinop record.19.v9 wff_logbinop
  record.19.v1 quant_all record.19.v2 quant_all logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop wff_quant
  wff_quant record.19.v1 logbinopimplies logbinopimplies record.19.v9 record.19.v10 wff_logbinop record.19.v9 wff_logbinop record.19.v2 quant_all logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals
  wff_atom wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop wff_quant record.19.v2 logbinopimplies logbinopimplies record.19.v9 record.19.v10 wff_logbinop record.19.v9 wff_logbinop logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7
  record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom
  wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop logbinopimplies logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3
  wff_logbinop logbinopimplies logbinopimplies record.19.v9 record.19.v10 wff_logbinop record.19.v9 wff_logbinop wff_logbinop record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant
  wff_quant logbinopimplies record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop record.19.v5 quant_all record.19.v7 wff_quant
  record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v8 record.19.v5 quant_all record.19.v7 wff_quant record.19.h0 record.19.h1 ax-mp
  record.19.v4 record.19.v5 quant_all record.19.v7 wff_quant record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant record.19.v6 record.19.v5 record.19.v7 all_elim alpha_2 ax-mp
  record.19.v4 quant_all record.19.v5 quant_all logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3 ax-1 ax-mp logbinopimplies record.19.v4 quant_all record.19.v5 quant_all
  logbinopimplies record.19.v7 record.19.v5 tvar record.19.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.19.v3 wff_logbinop logbinopimplies logbinopimplies record.19.v9 record.19.v10 wff_logbinop record.19.v9 wff_logbinop ax-1 ax-mp alpha_2
  alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.20.v0 $f wff v33v0 $.
record.20.v1 $f QUANT v33v1 $.
record.20.v2 $f var v33v2 $.
record.20.v3 $f QUANT v33v3 $.
record.20.v4 $f var v33v4 $.
record.20.v5 $f wff v33v5 $.
record.20.v6 $f wff v33v6 $.
record.20.v7 $f var v33v7 $.
record.20.v8 $f term v33v8 $.
record.20.v9 $f wff v33v9 $.
$d v33v9 v33v4 $.
$d v33v9 v33v2 $.
$d v33v8 v33v7 $.
$d v33v8 v33v4 $.
$d v33v8 v33v2 $.
$d v33v7 v33v4 $.
$d v33v7 v33v2 $.
record.20.h0 $e |- implies iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v1 v33v2 v33v3 v33v4 v33v6 v33v0 $.
record.20.h1 $e |- implies forall v33v7 implies = v33v7 v33v8 v33v9 iff v33v5 v33v6 $.
record.20.h2 $e |- forall v33v7 v33v9 $.
record.20 $p |- v33v0 $=
  logbinopiff record.20.v2 record.20.v1 record.20.v4 record.20.v3 record.20.v6 wff_quant wff_quant record.20.v2 record.20.v1 record.20.v4 record.20.v3 record.20.v5 wff_quant wff_quant wff_logbinop record.20.v0 record.20.v7 quant_all logbinopimplies record.20.v9 record.20.v7
  tvar record.20.v8 binpred_equals wff_atom wff_logbinop wff_quant logbinopiff record.20.v2 record.20.v1 record.20.v4 record.20.v3 record.20.v6 wff_quant wff_quant record.20.v2 record.20.v1 record.20.v4 record.20.v3 record.20.v5 wff_quant wff_quant wff_logbinop
  record.20.v7 quant_all record.20.v9 wff_quant record.20.v7 quant_all logbinopimplies record.20.v9 record.20.v7 tvar record.20.v8 binpred_equals wff_atom wff_logbinop wff_quant record.20.h2 record.20.v8 record.20.v7 record.20.v9 all_elim ax-mp record.20.v2
  record.20.v1 record.20.v7 quant_all logbinopimplies record.20.v9 record.20.v7 tvar record.20.v8 binpred_equals wff_atom wff_logbinop wff_quant record.20.v4 record.20.v3 record.20.v5 wff_quant record.20.v4 record.20.v3 record.20.v6 wff_quant record.20.v4 record.20.v3
  record.20.v7 quant_all logbinopimplies record.20.v9 record.20.v7 tvar record.20.v8 binpred_equals wff_atom wff_logbinop wff_quant record.20.v5 record.20.v6 record.20.h1 alpha_1 alpha_1 ax-mp record.20.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.21.v0 $f wff v33v0 $.
record.21.v1 $f var v33v1 $.
record.21.v2 $f QUANT v33v2 $.
record.21.v3 $f var v33v3 $.
record.21.v4 $f wff v33v4 $.
record.21.v5 $f wff v33v5 $.
record.21.v6 $f var v33v6 $.
record.21.v7 $f var v33v7 $.
record.21.v8 $f term v33v8 $.
record.21.v9 $f term v33v9 $.
record.21.v10 $f wff v33v10 $.
record.21.v11 $f wff v33v11 $.
$d v33v11 v33v7 $.
$d v33v11 v33v6 $.
$d v33v10 v33v7 $.
$d v33v10 v33v6 $.
$d v33v9 v33v7 $.
$d v33v7 v33v6 $.
$d v33v3 v33v0 $.
$d v33v1 v33v0 $.
record.21.h0 $e |- implies forall v33v6 forall v33v7 implies = v33v8 v33v9 implies implies implies v33v10 v33v11 iff v33v11 v33v10 iff iff v33v11 v33v10 implies v33v10 v33v11 implies v33v0 iff v33v4 v33v5 $.
record.21 $p |- implies v33v0 forall v33v1 iff v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 $=
  record.21.v1 record.21.v0 logbinopiff record.21.v3 record.21.v2 record.21.v5 wff_quant record.21.v3 record.21.v2 record.21.v4 wff_quant wff_logbinop record.21.v3 record.21.v2 record.21.v0 record.21.v4 record.21.v5 record.21.v6 quant_all record.21.v7 quant_all logbinopimplies
  logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop
  record.21.v8 record.21.v9 binpred_equals wff_atom wff_logbinop wff_quant wff_quant logbinopimplies logbinopiff record.21.v5 record.21.v4 wff_logbinop record.21.v0 wff_logbinop logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10
  record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop record.21.v6 quant_all record.21.v7 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies
  record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop record.21.v8 record.21.v9 binpred_equals
  wff_atom wff_logbinop wff_quant wff_quant logbinopimplies logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10
  record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop record.21.v11 record.21.v10 bi2 logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies
  record.21.v11 record.21.v10 wff_logbinop bi3 ax-mp record.21.v6 logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop
  logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop record.21.v7 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff
  record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop record.21.v8 record.21.v9 binpred_equals wff_atom wff_logbinop wff_quant record.21.v7 logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop
  logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10
  wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop record.21.v8 record.21.v9 binpred_equals wff_atom wff_logbinop
  logbinopimplies logbinopiff logbinopimplies record.21.v11 record.21.v10 wff_logbinop logbinopiff record.21.v10 record.21.v11 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v10 record.21.v11 wff_logbinop logbinopimplies record.21.v11 record.21.v10 wff_logbinop wff_logbinop wff_logbinop
  record.21.v8 record.21.v9 binpred_equals wff_atom ax-1 alpha_2 alpha_2 ax-mp record.21.h0 ax-mp alpha_1 alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.22.v0 $f wff v33v0 $.
record.22.v1 $f var v33v1 $.
record.22.v2 $f var v33v2 $.
record.22.v3 $f var v33v3 $.
record.22.v4 $f term v33v4 $.
record.22.v5 $f wff v33v5 $.
record.22.v6 $f var v33v6 $.
record.22.v7 $f var v33v7 $.
record.22.v8 $f var v33v8 $.
record.22.v9 $f wff v33v9 $.
record.22.v10 $f var v33v10 $.
$d v33v10 v33v8 $.
$d v33v10 v33v7 $.
$d v33v10 v33v6 $.
$d v33v10 v33v4 $.
$d v33v10 v33v3 $.
$d v33v10 v33v2 $.
$d v33v10 v33v1 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v8 v33v5 $.
$d v33v7 v33v5 $.
$d v33v6 v33v5 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
record.22.h0 $e |- implies forall v33v1 forall v33v2 forall v33v3 = S v33v4 S v33v4 v33v5 $.
record.22.h1 $e |- implies forall v33v6 forall v33v7 forall v33v8 implies v33v9 forall v33v10 v33v5 v33v0 $.
record.22 $p |- v33v0 $=
  record.22.v6 quant_all record.22.v7 quant_all record.22.v8 quant_all logbinopimplies record.22.v10 quant_all record.22.v5 wff_quant record.22.v9 wff_logbinop wff_quant wff_quant wff_quant record.22.v0 record.22.v10 quant_all record.22.v5 wff_quant record.22.v6
  quant_all record.22.v7 quant_all record.22.v8 quant_all logbinopimplies record.22.v10 quant_all record.22.v5 wff_quant record.22.v9 wff_logbinop wff_quant wff_quant wff_quant record.22.v1 quant_all record.22.v2 quant_all record.22.v3 quant_all record.22.v4
  tsucc record.22.v4 tsucc binpred_equals wff_atom wff_quant wff_quant wff_quant record.22.v10 quant_all record.22.v5 wff_quant record.22.v4 record.22.v4 binpred_equals wff_atom record.22.v1 quant_all record.22.v2 quant_all record.22.v3 quant_all
  record.22.v4 tsucc record.22.v4 tsucc binpred_equals wff_atom wff_quant wff_quant wff_quant record.22.v4 eq-refl record.22.v1 record.22.v4 record.22.v4 binpred_equals wff_atom record.22.v2 quant_all record.22.v3 quant_all record.22.v4 tsucc
  record.22.v4 tsucc binpred_equals wff_atom wff_quant wff_quant record.22.v2 record.22.v4 record.22.v4 binpred_equals wff_atom record.22.v3 quant_all record.22.v4 tsucc record.22.v4 tsucc binpred_equals wff_atom wff_quant record.22.v3 record.22.v4
  record.22.v4 binpred_equals wff_atom record.22.v4 tsucc record.22.v4 tsucc binpred_equals wff_atom record.22.v4 record.22.v4 eq-suc alpha_2 alpha_2 alpha_2 ax-mp record.22.v10 record.22.v1 quant_all record.22.v2 quant_all record.22.v3
  quant_all record.22.v4 tsucc record.22.v4 tsucc binpred_equals wff_atom wff_quant wff_quant wff_quant record.22.v5 record.22.h0 alpha_2 ax-mp record.22.v6 record.22.v10 quant_all record.22.v5 wff_quant record.22.v7 quant_all record.22.v8
  quant_all logbinopimplies record.22.v10 quant_all record.22.v5 wff_quant record.22.v9 wff_logbinop wff_quant wff_quant record.22.v7 record.22.v10 quant_all record.22.v5 wff_quant record.22.v8 quant_all logbinopimplies record.22.v10 quant_all record.22.v5 wff_quant
  record.22.v9 wff_logbinop wff_quant record.22.v8 record.22.v10 quant_all record.22.v5 wff_quant logbinopimplies record.22.v10 quant_all record.22.v5 wff_quant record.22.v9 wff_logbinop record.22.v10 quant_all record.22.v5 wff_quant record.22.v9 ax-1 alpha_2
  alpha_2 alpha_2 ax-mp record.22.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.23.v0 $f var v33v0 $.
record.23.v1 $f wff v33v1 $.
record.23.v2 $f term v33v2 $.
record.23.v3 $f term v33v3 $.
record.23.v4 $f term v33v4 $.
record.23.v5 $f term v33v5 $.
record.23.v6 $f term v33v6 $.
record.23.v7 $f term v33v7 $.
record.23.v8 $f term v33v8 $.
$d v33v8 v33v0 $.
$d v33v7 v33v0 $.
$d v33v6 v33v0 $.
$d v33v5 v33v0 $.
record.23.h0 $e |- implies implies and = v33v2 v33v3 = v33v3 v33v4 = v33v2 v33v4 implies iff intlt v33v5 v33v6 v33v7 v33v8 < + v33v5 v33v8 + v33v7 v33v6 v33v1 $.
record.23 $p |- forall v33v0 v33v1 $=
  logbinopiff record.23.v5 record.23.v8 binop_plus tbinop record.23.v7 record.23.v6 binop_plus tbinop binpred_less_than wff_atom record.23.v5 record.23.v6 record.23.v7 record.23.v8 wff_intlt wff_logbinop record.23.v0 quant_all record.23.v1 wff_quant record.23.v5
  record.23.v6 record.23.v7 record.23.v8 df-intlt record.23.v0 logbinopiff record.23.v5 record.23.v8 binop_plus tbinop record.23.v7 record.23.v6 binop_plus tbinop binpred_less_than wff_atom record.23.v5 record.23.v6 record.23.v7 record.23.v8 wff_intlt wff_logbinop
  record.23.v1 logbinopimplies record.23.v2 record.23.v4 binpred_equals wff_atom logbinopand record.23.v3 record.23.v4 binpred_equals wff_atom record.23.v2 record.23.v3 binpred_equals wff_atom wff_logbinop wff_logbinop logbinopimplies record.23.v1 logbinopiff record.23.v5 record.23.v8
  binop_plus tbinop record.23.v7 record.23.v6 binop_plus tbinop binpred_less_than wff_atom record.23.v5 record.23.v6 record.23.v7 record.23.v8 wff_intlt wff_logbinop wff_logbinop record.23.v2 record.23.v3 record.23.v4 eq-trans record.23.h0 ax-mp alpha_2
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.24.v0 $f wff v33v0 $.
record.24.v1 $f wff v33v1 $.
record.24.v2 $f wff v33v2 $.
record.24.v3 $f wff v33v3 $.
record.24.v4 $f var v33v4 $.
record.24.v5 $f QUANT v33v5 $.
record.24.v6 $f var v33v6 $.
record.24.v7 $f QUANT v33v7 $.
record.24.v8 $f var v33v8 $.
record.24.v9 $f QUANT v33v9 $.
record.24.v10 $f var v33v10 $.
record.24.v11 $f QUANT v33v11 $.
record.24.v12 $f var v33v12 $.
record.24.v13 $f var v33v13 $.
record.24.v14 $f term v33v14 $.
$d v33v14 v33v13 $.
$d v33v14 v33v12 $.
$d v33v14 v33v10 $.
$d v33v14 v33v8 $.
$d v33v14 v33v6 $.
$d v33v14 v33v4 $.
$d v33v13 v33v12 $.
$d v33v13 v33v11 $.
$d v33v13 v33v10 $.
$d v33v13 v33v9 $.
$d v33v13 v33v8 $.
$d v33v13 v33v7 $.
$d v33v13 v33v6 $.
$d v33v13 v33v5 $.
$d v33v13 v33v4 $.
$d v33v13 v33v3 $.
$d v33v12 v33v4 $.
$d v33v11 v33v4 $.
$d v33v10 v33v4 $.
$d v33v9 v33v4 $.
$d v33v8 v33v4 $.
$d v33v7 v33v4 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v4 v33v2 $.
record.24.h0 $e |- v33v1 $.
record.24.h1 $e |- implies v33v1 iff v33v2 v33v3 $.
record.24.h2 $e |- implies forall v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v3 v33v0 $.
record.24.h3 $e |- forall v33v13 implies = v33v13 v33v14 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v2 $.
record.24 $p |- v33v0 $=
  record.24.v4 quant_all record.24.v6 record.24.v5 record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v3 wff_quant wff_quant wff_quant wff_quant wff_quant record.24.v0 record.24.v13 quant_all logbinopimplies record.24.v6 record.24.v5
  record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v2 wff_quant wff_quant wff_quant wff_quant record.24.v13 tvar record.24.v14 binpred_equals wff_atom wff_logbinop wff_quant record.24.v4 quant_all record.24.v6 record.24.v5
  record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v3 wff_quant wff_quant wff_quant wff_quant wff_quant record.24.h3 record.24.v4 record.24.v13 quant_all logbinopimplies record.24.v6 record.24.v5 record.24.v8 record.24.v7 record.24.v10
  record.24.v9 record.24.v12 record.24.v11 record.24.v2 wff_quant wff_quant wff_quant wff_quant record.24.v13 tvar record.24.v14 binpred_equals wff_atom wff_logbinop wff_quant record.24.v6 record.24.v5 record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12
  record.24.v11 record.24.v3 wff_quant wff_quant wff_quant wff_quant record.24.v14 record.24.v13 record.24.v6 record.24.v5 record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v2 wff_quant wff_quant wff_quant wff_quant record.24.v6
  record.24.v5 record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v3 wff_quant wff_quant wff_quant wff_quant record.24.v6 record.24.v5 record.24.v13 tvar record.24.v14 binpred_equals wff_atom record.24.v8 record.24.v7 record.24.v10
  record.24.v9 record.24.v12 record.24.v11 record.24.v2 wff_quant wff_quant wff_quant record.24.v8 record.24.v7 record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v3 wff_quant wff_quant wff_quant record.24.v8 record.24.v7 record.24.v13 tvar record.24.v14
  binpred_equals wff_atom record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v2 wff_quant wff_quant record.24.v10 record.24.v9 record.24.v12 record.24.v11 record.24.v3 wff_quant wff_quant record.24.v10 record.24.v9 record.24.v13 tvar record.24.v14 binpred_equals
  wff_atom record.24.v12 record.24.v11 record.24.v2 wff_quant record.24.v12 record.24.v11 record.24.v3 wff_quant record.24.v12 record.24.v11 record.24.v13 tvar record.24.v14 binpred_equals wff_atom record.24.v2 record.24.v3 logbinopiff record.24.v3 record.24.v2 wff_logbinop
  logbinopimplies logbinopiff record.24.v3 record.24.v2 wff_logbinop record.24.v13 tvar record.24.v14 binpred_equals wff_atom wff_logbinop record.24.v1 logbinopiff record.24.v3 record.24.v2 wff_logbinop record.24.h0 record.24.h1 ax-mp logbinopiff record.24.v3 record.24.v2
  wff_logbinop record.24.v13 tvar record.24.v14 binpred_equals wff_atom ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 all_elim3 alpha_2 ax-mp record.24.h2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.25.v0 $f var v33v0 $.
record.25.v1 $f term v33v1 $.
record.25.v2 $f BINOP v33v2 $.
record.25.v3 $f term v33v3 $.
record.25.v4 $f term v33v4 $.
record.25.v5 $f term v33v5 $.
record.25.v6 $f term v33v6 $.
record.25.v7 $f term v33v7 $.
record.25.v8 $f term v33v8 $.
$d v33v6 v33v0 $.
$d v33v5 v33v0 $.
$d v33v4 v33v0 $.
$d v33v3 v33v0 $.
$d v33v1 v33v0 $.
record.25.h0 $e |- implies implies and divides v33v7 v33v8 < v33v7 v33v8 properdivides v33v7 v33v8 and = v33v3 v33v5 = v33v4 v33v6 $.
record.25 $p |- implies = v33v0 v33v1 = v33v2 v33v3 v33v4 v33v2 v33v5 v33v6 $=
  record.25.v3 record.25.v4 record.25.v2 tbinop record.25.v5 record.25.v6 record.25.v2 tbinop binpred_equals wff_atom logbinopimplies record.25.v3 record.25.v4 record.25.v2 tbinop record.25.v5 record.25.v6 record.25.v2 tbinop binpred_equals wff_atom record.25.v0
  tvar record.25.v1 binpred_equals wff_atom wff_logbinop logbinopand record.25.v4 record.25.v6 binpred_equals wff_atom record.25.v3 record.25.v5 binpred_equals wff_atom wff_logbinop record.25.v3 record.25.v4 record.25.v2 tbinop record.25.v5 record.25.v6 record.25.v2
  tbinop binpred_equals wff_atom logbinopimplies record.25.v7 record.25.v8 wff_properdivides logbinopand record.25.v7 record.25.v8 binpred_less_than wff_atom record.25.v7 record.25.v8 wff_divides wff_logbinop wff_logbinop logbinopand record.25.v4 record.25.v6 binpred_equals wff_atom
  record.25.v3 record.25.v5 binpred_equals wff_atom wff_logbinop logbinopiff logbinopand record.25.v7 record.25.v8 binpred_less_than wff_atom record.25.v7 record.25.v8 wff_divides wff_logbinop record.25.v7 record.25.v8 wff_properdivides wff_logbinop logbinopimplies record.25.v7 record.25.v8
  wff_properdivides logbinopand record.25.v7 record.25.v8 binpred_less_than wff_atom record.25.v7 record.25.v8 wff_divides wff_logbinop wff_logbinop record.25.v7 record.25.v8 df-properdivides record.25.v7 record.25.v8 wff_properdivides logbinopand record.25.v7 record.25.v8 binpred_less_than wff_atom
  record.25.v7 record.25.v8 wff_divides wff_logbinop bi2 ax-mp record.25.h0 ax-mp record.25.v3 record.25.v5 record.25.v4 record.25.v6 record.25.v2 eq-binop ax-mp record.25.v3 record.25.v4 record.25.v2 tbinop record.25.v5 record.25.v6 record.25.v2
  tbinop binpred_equals wff_atom record.25.v0 tvar record.25.v1 binpred_equals wff_atom ax-1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.26.v0 $f wff v33v0 $.
record.26.v1 $f QUANT v33v1 $.
record.26.v2 $f var v33v2 $.
record.26.v3 $f wff v33v3 $.
record.26.v4 $f wff v33v4 $.
record.26.v5 $f wff v33v5 $.
record.26.v6 $f var v33v6 $.
record.26.v7 $f var v33v7 $.
record.26.v8 $f var v33v8 $.
$d v33v8 v33v5 $.
$d v33v8 v33v4 $.
$d v33v8 v33v3 $.
$d v33v8 v33v2 $.
$d v33v8 v33v1 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v7 v33v3 $.
$d v33v7 v33v2 $.
$d v33v7 v33v1 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v6 v33v3 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
$d v33v4 v33v2 $.
$d v33v3 v33v2 $.
record.26.h0 $e |- implies iff v33v1 v33v2 v33v3 v33v1 v33v2 v33v4 v33v5 $.
record.26.h1 $e |- implies forall v33v6 forall v33v7 forall v33v8 v33v5 v33v0 $.
record.26.h2 $e |- iff v33v4 v33v3 $.
record.26 $p |- v33v0 $=
  record.26.v6 quant_all record.26.v7 quant_all record.26.v8 quant_all record.26.v5 wff_quant wff_quant wff_quant record.26.v0 logbinopiff record.26.v2 record.26.v1 record.26.v4 wff_quant record.26.v2 record.26.v1 record.26.v3 wff_quant wff_logbinop record.26.v6
  quant_all record.26.v7 quant_all record.26.v8 quant_all record.26.v5 wff_quant wff_quant wff_quant logbinopimplies record.26.v3 record.26.v4 wff_logbinop logbinopiff record.26.v2 record.26.v1 record.26.v4 wff_quant record.26.v2 record.26.v1 record.26.v3 wff_quant
  wff_logbinop logbinopiff record.26.v3 record.26.v4 wff_logbinop logbinopimplies record.26.v3 record.26.v4 wff_logbinop record.26.h2 record.26.v4 record.26.v3 bi1 ax-mp record.26.v2 record.26.v1 logbinopimplies record.26.v3 record.26.v4 wff_logbinop record.26.v3 record.26.v4
  logbinopimplies record.26.v4 record.26.v3 wff_logbinop logbinopimplies logbinopiff record.26.v4 record.26.v3 wff_logbinop logbinopimplies record.26.v3 record.26.v4 wff_logbinop wff_logbinop logbinopiff record.26.v3 record.26.v4 wff_logbinop logbinopimplies record.26.v4 record.26.v3 wff_logbinop
  record.26.h2 record.26.v4 record.26.v3 bi2 ax-mp record.26.v3 record.26.v4 bi3 ax-mp alpha_1 ax-mp record.26.v6 logbinopiff record.26.v2 record.26.v1 record.26.v4 wff_quant record.26.v2 record.26.v1 record.26.v3 wff_quant wff_logbinop
  record.26.v7 quant_all record.26.v8 quant_all record.26.v5 wff_quant wff_quant record.26.v7 logbinopiff record.26.v2 record.26.v1 record.26.v4 wff_quant record.26.v2 record.26.v1 record.26.v3 wff_quant wff_logbinop record.26.v8 quant_all record.26.v5 wff_quant
  record.26.v8 logbinopiff record.26.v2 record.26.v1 record.26.v4 wff_quant record.26.v2 record.26.v1 record.26.v3 wff_quant wff_logbinop record.26.v5 record.26.h0 alpha_2 alpha_2 alpha_2 ax-mp record.26.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.27.v0 $f wff v33v0 $.
record.27.v1 $f var v33v1 $.
record.27.v2 $f term v33v2 $.
record.27.v3 $f var v33v3 $.
record.27.v4 $f var v33v4 $.
$d v33v4 v33v3 $.
$d v33v4 v33v1 $.
$d v33v2 v33v1 $.
record.27.h0 $e |- implies forall v33v1 implies = v33v1 v33v2 forall v33v3 = S 0 S * v33v4 0 v33v0 $.
record.27 $p |- v33v0 $=
  record.27.v1 quant_all logbinopimplies record.27.v3 quant_all tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom wff_quant record.27.v1 tvar record.27.v2 binpred_equals wff_atom wff_logbinop
  wff_quant record.27.v0 record.27.v1 quant_all record.27.v3 quant_all tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom wff_quant wff_quant record.27.v1 quant_all logbinopimplies record.27.v3
  quant_all tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom wff_quant record.27.v1 tvar record.27.v2 binpred_equals wff_atom wff_logbinop wff_quant tzero record.27.v4 tvar
  tzero binop_times tbinop binpred_equals wff_atom record.27.v1 quant_all record.27.v3 quant_all tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom wff_quant wff_quant record.27.v4
  pa_ax5 record.27.v1 tzero record.27.v4 tvar tzero binop_times tbinop binpred_equals wff_atom record.27.v3 quant_all tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom
  wff_quant record.27.v3 tzero record.27.v4 tvar tzero binop_times tbinop binpred_equals wff_atom tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom tzero record.27.v4
  tvar tzero binop_times tbinop eq-suc alpha_2 alpha_2 ax-mp record.27.v2 record.27.v1 record.27.v3 quant_all tzero tsucc record.27.v4 tvar tzero binop_times tbinop tsucc binpred_equals wff_atom
  wff_quant all_elim ax-mp record.27.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.28.v0 $f BINPRED v33v0 $.
record.28.v1 $f term v33v1 $.
record.28.v2 $f term v33v2 $.
record.28.v3 $f term v33v3 $.
record.28.v4 $f term v33v4 $.
record.28.v5 $f var v33v5 $.
record.28.v6 $f term v33v6 $.
record.28.v7 $f wff v33v7 $.
record.28.v8 $f term v33v8 $.
record.28.v9 $f term v33v9 $.
record.28.v10 $f var v33v10 $.
record.28.v11 $f var v33v11 $.
$d v33v11 v33v9 $.
$d v33v11 v33v8 $.
$d v33v11 v33v5 $.
$d v33v10 v33v9 $.
$d v33v10 v33v8 $.
$d v33v10 v33v5 $.
$d v33v9 v33v5 $.
$d v33v8 v33v5 $.
$d v33v6 v33v5 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
record.28.h0 $e |- implies = v33v5 v33v6 iff v33v7 and = v33v1 v33v3 = v33v2 v33v4 $.
record.28.h1 $e |- implies implies = v33v8 v33v9 forall v33v10 forall v33v11 = v33v9 v33v8 v33v7 $.
record.28 $p |- iff v33v0 v33v1 v33v2 v33v0 v33v3 v33v4 $=
  logbinopand record.28.v2 record.28.v4 binpred_equals wff_atom record.28.v1 record.28.v3 binpred_equals wff_atom wff_logbinop logbinopiff record.28.v3 record.28.v4 record.28.v0 wff_atom record.28.v1 record.28.v2 record.28.v0 wff_atom wff_logbinop record.28.v5 quant_all
  logbinopimplies record.28.v7 record.28.v5 tvar record.28.v6 binpred_equals wff_atom wff_logbinop wff_quant logbinopand record.28.v2 record.28.v4 binpred_equals wff_atom record.28.v1 record.28.v3 binpred_equals wff_atom wff_logbinop record.28.v5 quant_all record.28.v7
  wff_quant record.28.v5 quant_all logbinopimplies record.28.v7 record.28.v5 tvar record.28.v6 binpred_equals wff_atom wff_logbinop wff_quant logbinopimplies record.28.v10 quant_all record.28.v11 quant_all record.28.v9 record.28.v8 binpred_equals wff_atom wff_quant
  wff_quant record.28.v8 record.28.v9 binpred_equals wff_atom wff_logbinop record.28.v5 quant_all record.28.v7 wff_quant record.28.v10 record.28.v8 record.28.v9 binpred_equals wff_atom record.28.v11 quant_all record.28.v9 record.28.v8 binpred_equals wff_atom wff_quant
  record.28.v11 record.28.v8 record.28.v9 binpred_equals wff_atom record.28.v9 record.28.v8 binpred_equals wff_atom record.28.v8 record.28.v9 eq-sym alpha_2 alpha_2 record.28.v5 logbinopimplies record.28.v10 quant_all record.28.v11 quant_all record.28.v9 record.28.v8
  binpred_equals wff_atom wff_quant wff_quant record.28.v8 record.28.v9 binpred_equals wff_atom wff_logbinop record.28.v7 record.28.h1 alpha_2 ax-mp record.28.v6 record.28.v5 record.28.v7 all_elim ax-mp record.28.v6 record.28.v5 record.28.v7 logbinopand
  record.28.v2 record.28.v4 binpred_equals wff_atom record.28.v1 record.28.v3 binpred_equals wff_atom wff_logbinop record.28.h0 all_elim3 ax-mp record.28.v1 record.28.v3 record.28.v2 record.28.v4 record.28.v0 eq-congr ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.29.v0 $f term v33v0 $.
record.29.v1 $f term v33v1 $.
record.29.v2 $f var v33v2 $.
record.29.v3 $f var v33v3 $.
record.29.v4 $f term v33v4 $.
$d v33v3 v33v2 $.
record.29.h0 $e |- implies forall v33v2 = * v33v3 0 0 and = v33v0 v33v4 = v33v4 v33v1 $.
record.29 $p |- = v33v0 v33v1 $=
  logbinopand record.29.v4 record.29.v1 binpred_equals wff_atom record.29.v0 record.29.v4 binpred_equals wff_atom wff_logbinop record.29.v0 record.29.v1 binpred_equals wff_atom record.29.v2 quant_all record.29.v3 tvar tzero binop_times tbinop tzero
  binpred_equals wff_atom wff_quant logbinopand record.29.v4 record.29.v1 binpred_equals wff_atom record.29.v0 record.29.v4 binpred_equals wff_atom wff_logbinop tzero record.29.v3 tvar tzero binop_times tbinop binpred_equals wff_atom record.29.v2
  quant_all record.29.v3 tvar tzero binop_times tbinop tzero binpred_equals wff_atom wff_quant record.29.v3 pa_ax5 record.29.v2 tzero record.29.v3 tvar tzero binop_times tbinop binpred_equals wff_atom record.29.v3
  tvar tzero binop_times tbinop tzero binpred_equals wff_atom tzero record.29.v3 tvar tzero binop_times tbinop eq-sym alpha_2 ax-mp record.29.h0 ax-mp record.29.v0 record.29.v4 record.29.v1 eq-trans
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.30.v0 $f var v33v0 $.
record.30.v1 $f term v33v1 $.
record.30.v2 $f wff v33v2 $.
record.30.v3 $f var v33v3 $.
$d v33v3 v33v0 $.
$d v33v1 v33v0 $.
record.30 $p |- implies = v33v0 v33v1 implies v33v2 = + v33v3 0 v33v3 $=
  logbinopimplies record.30.v3 tvar tzero binop_plus tbinop record.30.v3 tvar binpred_equals wff_atom record.30.v2 wff_logbinop logbinopimplies logbinopimplies record.30.v3 tvar tzero binop_plus tbinop record.30.v3 tvar binpred_equals
  wff_atom record.30.v2 wff_logbinop record.30.v0 tvar record.30.v1 binpred_equals wff_atom wff_logbinop record.30.v3 tvar tzero binop_plus tbinop record.30.v3 tvar binpred_equals wff_atom logbinopimplies record.30.v3 tvar tzero
  binop_plus tbinop record.30.v3 tvar binpred_equals wff_atom record.30.v2 wff_logbinop record.30.v3 tvar record.30.v3 tvar tzero binop_plus tbinop binpred_equals wff_atom record.30.v3 tvar tzero binop_plus tbinop
  record.30.v3 tvar binpred_equals wff_atom record.30.v3 pa_ax3 record.30.v3 tvar record.30.v3 tvar tzero binop_plus tbinop eq-sym ax-mp record.30.v3 tvar tzero binop_plus tbinop record.30.v3 tvar
  binpred_equals wff_atom record.30.v2 ax-1 ax-mp logbinopimplies record.30.v3 tvar tzero binop_plus tbinop record.30.v3 tvar binpred_equals wff_atom record.30.v2 wff_logbinop record.30.v0 tvar record.30.v1 binpred_equals wff_atom
  ax-1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.31.v0 $f var v33v0 $.
record.31.v1 $f var v33v1 $.
record.31.v2 $f QUANT v33v2 $.
record.31.v3 $f var v33v3 $.
record.31.v4 $f QUANT v33v4 $.
record.31.v5 $f var v33v5 $.
record.31.v6 $f term v33v6 $.
record.31.v7 $f term v33v7 $.
record.31.v8 $f term v33v8 $.
record.31.v9 $f term v33v9 $.
record.31.v10 $f wff v33v10 $.
record.31.v11 $f wff v33v11 $.
$d v33v5 v33v10 $.
$d v33v5 v33v11 $.
$d v33v3 v33v10 $.
$d v33v3 v33v11 $.
$d v33v1 v33v10 $.
$d v33v1 v33v11 $.
$d v33v0 v33v10 $.
$d v33v0 v33v11 $.
record.31 $p |- forall v33v0 forall v33v1 iff v33v2 v33v3 v33v4 v33v5 seqat v33v6 v33v7 v33v8 v33v9 v33v2 v33v3 v33v4 v33v5 beta v33v6 v33v7 v33v8 v33v9 $=
  logbinopimplies logbinopimplies record.31.v10 record.31.v11 wff_logbinop record.31.v10 wff_logbinop record.31.v0 quant_all record.31.v1 quant_all logbinopiff record.31.v3 record.31.v2 record.31.v5 record.31.v4 record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta wff_quant
  wff_quant record.31.v3 record.31.v2 record.31.v5 record.31.v4 record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat wff_quant wff_quant wff_logbinop wff_quant wff_quant record.31.v10 record.31.v11 ax-1 record.31.v0 logbinopimplies logbinopimplies record.31.v10
  record.31.v11 wff_logbinop record.31.v10 wff_logbinop record.31.v1 quant_all logbinopiff record.31.v3 record.31.v2 record.31.v5 record.31.v4 record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta wff_quant wff_quant record.31.v3 record.31.v2 record.31.v5 record.31.v4
  record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat wff_quant wff_quant wff_logbinop wff_quant record.31.v1 logbinopimplies logbinopimplies record.31.v10 record.31.v11 wff_logbinop record.31.v10 wff_logbinop logbinopiff record.31.v3 record.31.v2 record.31.v5 record.31.v4
  record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta wff_quant wff_quant record.31.v3 record.31.v2 record.31.v5 record.31.v4 record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat wff_quant wff_quant wff_logbinop record.31.v3 record.31.v2 logbinopimplies
  logbinopimplies record.31.v10 record.31.v11 wff_logbinop record.31.v10 wff_logbinop record.31.v5 record.31.v4 record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat wff_quant record.31.v5 record.31.v4 record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta wff_quant
  record.31.v5 record.31.v4 logbinopimplies logbinopimplies record.31.v10 record.31.v11 wff_logbinop record.31.v10 wff_logbinop record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta logbinopiff record.31.v6 record.31.v7
  record.31.v8 record.31.v9 wff_beta record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat wff_logbinop logbinopimplies logbinopiff record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_seqat wff_logbinop
  logbinopimplies logbinopimplies record.31.v10 record.31.v11 wff_logbinop record.31.v10 wff_logbinop wff_logbinop record.31.v6 record.31.v7 record.31.v8 record.31.v9 df-seqat logbinopiff record.31.v6 record.31.v7 record.31.v8 record.31.v9 wff_beta record.31.v6 record.31.v7 record.31.v8
  record.31.v9 wff_seqat wff_logbinop logbinopimplies logbinopimplies record.31.v10 record.31.v11 wff_logbinop record.31.v10 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.32.v0 $f var v33v0 $.
record.32.v1 $f term v33v1 $.
record.32.v2 $f var v33v2 $.
record.32.v3 $f QUANT v33v3 $.
record.32.v4 $f var v33v4 $.
record.32.v5 $f wff v33v5 $.
record.32.v6 $f wff v33v6 $.
record.32.v7 $f term v33v7 $.
record.32.v8 $f term v33v8 $.
record.32.v9 $f term v33v9 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
record.32.h0 $e |- implies iff qvalid v33v7 v33v8 v33v9 positive v33v9 iff v33v5 v33v6 $.
record.32 $p |- implies = v33v0 v33v1 forall v33v2 iff v33v3 v33v4 v33v5 v33v3 v33v4 v33v6 $=
  record.32.v2 record.32.v0 tvar record.32.v1 binpred_equals wff_atom logbinopiff record.32.v4 record.32.v3 record.32.v6 wff_quant record.32.v4 record.32.v3 record.32.v5 wff_quant wff_logbinop record.32.v4 record.32.v3 record.32.v0 tvar record.32.v1 binpred_equals
  wff_atom record.32.v5 record.32.v6 logbinopiff record.32.v6 record.32.v5 wff_logbinop logbinopimplies logbinopiff record.32.v6 record.32.v5 wff_logbinop record.32.v0 tvar record.32.v1 binpred_equals wff_atom wff_logbinop logbinopiff record.32.v9 wff_positive record.32.v7
  record.32.v8 record.32.v9 wff_qvalid wff_logbinop logbinopiff record.32.v6 record.32.v5 wff_logbinop record.32.v7 record.32.v8 record.32.v9 df-qvalid record.32.h0 ax-mp logbinopiff record.32.v6 record.32.v5 wff_logbinop record.32.v0 tvar record.32.v1 binpred_equals
  wff_atom ax-1 ax-mp alpha_1 alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.33.v0 $f wff v33v0 $.
record.33.v1 $f wff v33v1 $.
record.33.v2 $f wff v33v2 $.
record.33.v3 $f wff v33v3 $.
record.33.h0 $e |- v33v1 $.
record.33.h1 $e |- v33v2 $.
record.33.h2 $e |- implies implies v33v3 v33v1 implies v33v2 v33v0 $.
record.33 $p |- v33v0 $=
  record.33.v2 record.33.v0 record.33.h1 logbinopimplies record.33.v1 record.33.v3 wff_logbinop logbinopimplies record.33.v0 record.33.v2 wff_logbinop record.33.v1 logbinopimplies record.33.v1 record.33.v3 wff_logbinop record.33.h0 record.33.v1 record.33.v3 ax-1 ax-mp record.33.h2
  ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.34.v0 $f var v33v0 $.
record.34.v1 $f QUANT v33v1 $.
record.34.v2 $f var v33v2 $.
record.34.v3 $f wff v33v3 $.
record.34.v4 $f var v33v4 $.
record.34.v5 $f term v33v5 $.
record.34.v6 $f wff v33v6 $.
record.34.v7 $f term v33v7 $.
$d v33v6 v33v0 $.
$d v33v5 v33v4 $.
$d v33v5 v33v2 $.
$d v33v5 v33v0 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.34.h0 $e |- implies = v33v4 v33v5 iff v33v6 v33v3 $.
record.34.h1 $e |- implies iff positive v33v7 < 0 v33v7 forall v33v4 v33v1 v33v2 v33v6 $.
record.34 $p |- forall v33v0 v33v1 v33v2 v33v3 $=
  record.34.v4 quant_all logbinopimplies record.34.v2 record.34.v1 record.34.v6 wff_quant record.34.v4 tvar record.34.v5 binpred_equals wff_atom wff_logbinop wff_quant record.34.v0 quant_all record.34.v2 record.34.v1 record.34.v3 wff_quant wff_quant record.34.v4
  quant_all record.34.v2 record.34.v1 record.34.v6 wff_quant wff_quant record.34.v4 quant_all logbinopimplies record.34.v2 record.34.v1 record.34.v6 wff_quant record.34.v4 tvar record.34.v5 binpred_equals wff_atom wff_logbinop wff_quant logbinopiff tzero
  record.34.v7 binpred_less_than wff_atom record.34.v7 wff_positive wff_logbinop record.34.v4 quant_all record.34.v2 record.34.v1 record.34.v6 wff_quant wff_quant record.34.v7 df-positive record.34.h1 ax-mp record.34.v5 record.34.v4 record.34.v2 record.34.v1 record.34.v6
  wff_quant all_elim ax-mp record.34.v0 record.34.v4 quant_all logbinopimplies record.34.v2 record.34.v1 record.34.v6 wff_quant record.34.v4 tvar record.34.v5 binpred_equals wff_atom wff_logbinop wff_quant record.34.v2 record.34.v1 record.34.v3 wff_quant
  record.34.v5 record.34.v4 record.34.v2 record.34.v1 record.34.v6 wff_quant record.34.v2 record.34.v1 record.34.v3 wff_quant record.34.v2 record.34.v1 record.34.v4 tvar record.34.v5 binpred_equals wff_atom record.34.v6 record.34.v3 record.34.h0 alpha_1 all_elim3
  alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 $.
record.35.v0 $f wff v33v0 $.
record.35.v1 $f var v33v1 $.
record.35.v2 $f var v33v2 $.
record.35.v3 $f var v33v3 $.
record.35.v4 $f wff v33v4 $.
record.35.v5 $f wff v33v5 $.
record.35.v6 $f QUANT v33v6 $.
record.35.v7 $f var v33v7 $.
record.35.v8 $f QUANT v33v8 $.
record.35.v9 $f var v33v9 $.
record.35.v10 $f QUANT v33v10 $.
record.35.v11 $f var v33v11 $.
record.35.v12 $f QUANT v33v12 $.
record.35.v13 $f var v33v13 $.
$d v33v13 v33v3 $.
$d v33v11 v33v3 $.
$d v33v9 v33v3 $.
$d v33v7 v33v3 $.
record.35.h0 $e |- = S v33v1 S v33v2 $.
record.35.h1 $e |- implies = v33v1 v33v2 implies = + v33v3 0 v33v3 iff v33v4 v33v5 $.
record.35.h2 $e |- implies iff v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v4 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v5 v33v0 $.
record.35 $p |- v33v0 $=
  logbinopiff record.35.v7 record.35.v6 record.35.v9 record.35.v8 record.35.v11 record.35.v10 record.35.v13 record.35.v12 record.35.v5 wff_quant wff_quant wff_quant wff_quant record.35.v7 record.35.v6 record.35.v9 record.35.v8 record.35.v11 record.35.v10 record.35.v13 record.35.v12
  record.35.v4 wff_quant wff_quant wff_quant wff_quant wff_logbinop record.35.v0 record.35.v3 tvar tzero binop_plus tbinop record.35.v3 tvar binpred_equals wff_atom logbinopiff record.35.v7 record.35.v6 record.35.v9 record.35.v8 record.35.v11
  record.35.v10 record.35.v13 record.35.v12 record.35.v5 wff_quant wff_quant wff_quant wff_quant record.35.v7 record.35.v6 record.35.v9 record.35.v8 record.35.v11 record.35.v10 record.35.v13 record.35.v12 record.35.v4 wff_quant wff_quant wff_quant wff_quant wff_logbinop
  record.35.v3 tvar record.35.v3 tvar tzero binop_plus tbinop binpred_equals wff_atom record.35.v3 tvar tzero binop_plus tbinop record.35.v3 tvar binpred_equals wff_atom record.35.v3 pa_ax3 record.35.v3 tvar
  record.35.v3 tvar tzero binop_plus tbinop eq-sym ax-mp record.35.v7 record.35.v6 record.35.v3 tvar tzero binop_plus tbinop record.35.v3 tvar binpred_equals wff_atom record.35.v9 record.35.v8 record.35.v11 record.35.v10
  record.35.v13 record.35.v12 record.35.v4 wff_quant wff_quant wff_quant record.35.v9 record.35.v8 record.35.v11 record.35.v10 record.35.v13 record.35.v12 record.35.v5 wff_quant wff_quant wff_quant record.35.v9 record.35.v8 record.35.v3 tvar tzero binop_plus
  tbinop record.35.v3 tvar binpred_equals wff_atom record.35.v11 record.35.v10 record.35.v13 record.35.v12 record.35.v4 wff_quant wff_quant record.35.v11 record.35.v10 record.35.v13 record.35.v12 record.35.v5 wff_quant wff_quant record.35.v11 record.35.v10 record.35.v3
  tvar tzero binop_plus tbinop record.35.v3 tvar binpred_equals wff_atom record.35.v13 record.35.v12 record.35.v4 wff_quant record.35.v13 record.35.v12 record.35.v5 wff_quant record.35.v13 record.35.v12 record.35.v3 tvar tzero binop_plus
  tbinop record.35.v3 tvar binpred_equals wff_atom record.35.v4 record.35.v5 record.35.v1 tvar record.35.v2 tvar binpred_equals wff_atom logbinopimplies logbinopiff record.35.v5 record.35.v4 wff_logbinop record.35.v3 tvar tzero binop_plus
  tbinop record.35.v3 tvar binpred_equals wff_atom wff_logbinop record.35.v1 tvar tsucc record.35.v2 tvar tsucc binpred_equals wff_atom record.35.v1 tvar record.35.v2 tvar binpred_equals wff_atom record.35.h0 record.35.v1
  record.35.v2 pa_ax2 ax-mp record.35.h1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 ax-mp record.35.h2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.36.v0 $f var v33v0 $.
record.36.v1 $f var v33v1 $.
record.36.v2 $f var v33v2 $.
record.36.v3 $f QUANT v33v3 $.
record.36.v4 $f var v33v4 $.
record.36.v5 $f term v33v5 $.
record.36.v6 $f term v33v6 $.
record.36.v7 $f term v33v7 $.
record.36.v8 $f term v33v8 $.
record.36.v9 $f term v33v9 $.
record.36.v10 $f wff v33v10 $.
record.36.v11 $f wff v33v11 $.
$d v33v4 v33v10 $.
$d v33v4 v33v11 $.
$d v33v2 v33v10 $.
$d v33v2 v33v11 $.
$d v33v1 v33v10 $.
$d v33v1 v33v11 $.
$d v33v0 v33v10 $.
$d v33v0 v33v11 $.
record.36 $p |- forall v33v0 forall v33v1 forall v33v2 iff v33v3 v33v4 sqrtinterval v33v5 v33v6 v33v7 v33v8 v33v9 v33v3 v33v4 and sqrtlower v33v5 v33v6 v33v7 sqrtupper v33v5 v33v8 v33v9 $=
  logbinopimplies logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10 wff_logbinop record.36.v0 quant_all record.36.v1 quant_all record.36.v2 quant_all logbinopiff record.36.v4 record.36.v3 logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper record.36.v5
  record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop wff_quant record.36.v4 record.36.v3 record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval wff_quant wff_logbinop wff_quant wff_quant wff_quant record.36.v10 record.36.v11 ax-1 record.36.v0
  logbinopimplies logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10 wff_logbinop record.36.v1 quant_all record.36.v2 quant_all logbinopiff record.36.v4 record.36.v3 logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper record.36.v5 record.36.v6 record.36.v7
  wff_sqrtlower wff_logbinop wff_quant record.36.v4 record.36.v3 record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval wff_quant wff_logbinop wff_quant wff_quant record.36.v1 logbinopimplies logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10
  wff_logbinop record.36.v2 quant_all logbinopiff record.36.v4 record.36.v3 logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper record.36.v5 record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop wff_quant record.36.v4 record.36.v3 record.36.v5 record.36.v6 record.36.v7
  record.36.v8 record.36.v9 wff_sqrtinterval wff_quant wff_logbinop wff_quant record.36.v2 logbinopimplies logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10 wff_logbinop logbinopiff record.36.v4 record.36.v3 logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper
  record.36.v5 record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop wff_quant record.36.v4 record.36.v3 record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval wff_quant wff_logbinop record.36.v4 record.36.v3 logbinopimplies logbinopimplies record.36.v10 record.36.v11
  wff_logbinop record.36.v10 wff_logbinop record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper record.36.v5 record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop logbinopiff logbinopand record.36.v5
  record.36.v8 record.36.v9 wff_sqrtupper record.36.v5 record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval wff_logbinop logbinopimplies logbinopiff logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper
  record.36.v5 record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval wff_logbinop logbinopimplies logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10 wff_logbinop wff_logbinop record.36.v5 record.36.v6
  record.36.v7 record.36.v8 record.36.v9 df-sqrtinterval logbinopiff logbinopand record.36.v5 record.36.v8 record.36.v9 wff_sqrtupper record.36.v5 record.36.v6 record.36.v7 wff_sqrtlower wff_logbinop record.36.v5 record.36.v6 record.36.v7 record.36.v8 record.36.v9 wff_sqrtinterval wff_logbinop
  logbinopimplies logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10 wff_logbinop ax-1 ax-mp alpha_1 alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.37.v0 $f var v33v0 $.
record.37.v1 $f var v33v1 $.
record.37.v2 $f var v33v2 $.
record.37.v3 $f var v33v3 $.
record.37.v4 $f term v33v4 $.
record.37.v5 $f var v33v5 $.
record.37.v6 $f var v33v6 $.
record.37.v7 $f wff v33v7 $.
record.37.v8 $f wff v33v8 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v8 v33v3 $.
$d v33v8 v33v2 $.
$d v33v8 v33v1 $.
$d v33v8 v33v0 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v3 $.
$d v33v7 v33v2 $.
$d v33v7 v33v1 $.
$d v33v7 v33v0 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
$d v33v6 v33v0 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v4 v33v3 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
record.37 $p |- forall v33v0 forall v33v1 forall v33v2 forall v33v3 implies = v33v3 v33v4 forall v33v5 forall v33v6 implies implies implies v33v7 v33v8 implies v33v8 v33v7 implies implies v33v7 v33v8 iff v33v7 v33v8 $=
  record.37.v3 quant_all record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop
  logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.37.v0 quant_all record.37.v1 quant_all record.37.v2 quant_all record.37.v3 quant_all logbinopimplies record.37.v5 quant_all record.37.v6 quant_all
  logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop
  wff_quant wff_quant record.37.v3 tvar record.37.v4 binpred_equals wff_atom wff_logbinop wff_quant wff_quant wff_quant wff_quant logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v7 record.37.v8 wff_logbinop
  wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop record.37.v3 quant_all record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop
  wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.37.v7 record.37.v8 bi3 record.37.v3 logbinopimplies logbinopimplies logbinopiff
  record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v7 record.37.v8 wff_logbinop wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7
  wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant record.37.v5 logbinopimplies logbinopimplies
  logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v7 record.37.v8 wff_logbinop wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop
  logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant record.37.v6 logbinopimplies logbinopimplies logbinopiff record.37.v8
  record.37.v7 wff_logbinop logbinopimplies record.37.v7 record.37.v8 wff_logbinop wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop
  wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopiff record.37.v8
  record.37.v7 wff_logbinop ax-2 alpha_2 alpha_2 alpha_2 ax-mp record.37.v0 record.37.v3 quant_all record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8
  record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.37.v1 quant_all record.37.v2 quant_all record.37.v3
  quant_all logbinopimplies record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop
  logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant record.37.v3 tvar record.37.v4 binpred_equals wff_atom wff_logbinop wff_quant wff_quant wff_quant record.37.v1 record.37.v3 quant_all record.37.v5 quant_all
  record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop
  wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.37.v2 quant_all record.37.v3 quant_all logbinopimplies record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8
  record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant record.37.v3 tvar record.37.v4 binpred_equals wff_atom wff_logbinop
  wff_quant wff_quant record.37.v2 record.37.v3 quant_all record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies
  record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.37.v3 quant_all logbinopimplies record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff
  record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant record.37.v3
  tvar record.37.v4 binpred_equals wff_atom wff_logbinop wff_quant record.37.v4 record.37.v3 record.37.v5 quant_all record.37.v6 quant_all logbinopimplies logbinopimplies logbinopiff record.37.v8 record.37.v7 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop
  wff_logbinop logbinopimplies logbinopimplies record.37.v7 record.37.v8 wff_logbinop logbinopimplies record.37.v8 record.37.v7 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_quant all_elim alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.38.v0 $f var v33v0 $.
record.38.v1 $f var v33v1 $.
record.38.v2 $f var v33v2 $.
record.38.v3 $f wff v33v3 $.
record.38.v4 $f wff v33v4 $.
record.38.v5 $f QUANT v33v5 $.
record.38.v6 $f var v33v6 $.
record.38.v7 $f term v33v7 $.
record.38.v8 $f term v33v8 $.
record.38.v9 $f var v33v9 $.
record.38.v10 $f var v33v10 $.
$d v33v10 v33v9 $.
$d v33v10 v33v6 $.
$d v33v9 v33v6 $.
$d v33v6 v33v1 $.
$d v33v6 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.38.h0 $e |- implies iff v33v5 v33v6 v33v3 v33v5 v33v6 v33v4 iff v33v3 v33v4 $.
record.38.h1 $e |- implies iff gt v33v7 v33v8 < v33v8 v33v7 iff forall v33v9 = v33v10 v33v10 iff v33v3 v33v4 $.
record.38 $p |- implies forall v33v0 = v33v1 v33v1 forall v33v2 iff v33v3 v33v4 $=
  record.38.v2 record.38.v0 quant_all record.38.v1 tvar record.38.v1 tvar binpred_equals wff_atom wff_quant logbinopiff record.38.v4 record.38.v3 wff_logbinop logbinopiff record.38.v4 record.38.v3 wff_logbinop logbinopimplies logbinopiff record.38.v4 record.38.v3
  wff_logbinop record.38.v0 quant_all record.38.v1 tvar record.38.v1 tvar binpred_equals wff_atom wff_quant wff_logbinop logbinopiff record.38.v6 record.38.v5 record.38.v4 wff_quant record.38.v6 record.38.v5 record.38.v3 wff_quant wff_logbinop logbinopiff
  record.38.v4 record.38.v3 wff_logbinop record.38.v9 quant_all record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom wff_quant logbinopiff record.38.v6 record.38.v5 record.38.v4 wff_quant record.38.v6 record.38.v5 record.38.v3 wff_quant wff_logbinop
  record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom record.38.v9 quant_all record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom wff_quant record.38.v10 tvar eq-refl record.38.v9 record.38.v10 tvar record.38.v10
  tvar binpred_equals wff_atom record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom record.38.v10 tvar record.38.v10 tvar eq-sym alpha_2 ax-mp record.38.v6 record.38.v5 record.38.v9 quant_all record.38.v10 tvar
  record.38.v10 tvar binpred_equals wff_atom wff_quant record.38.v3 record.38.v4 logbinopiff logbinopiff record.38.v4 record.38.v3 wff_logbinop record.38.v9 quant_all record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom wff_quant wff_logbinop
  logbinopimplies logbinopiff record.38.v4 record.38.v3 wff_logbinop record.38.v9 quant_all record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom wff_quant wff_logbinop logbinopiff record.38.v8 record.38.v7 binpred_less_than wff_atom record.38.v7 record.38.v8
  wff_gt wff_logbinop logbinopiff logbinopiff record.38.v4 record.38.v3 wff_logbinop record.38.v9 quant_all record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom wff_quant wff_logbinop record.38.v7 record.38.v8 df-gt record.38.h1 ax-mp
  record.38.v9 quant_all record.38.v10 tvar record.38.v10 tvar binpred_equals wff_atom wff_quant logbinopiff record.38.v4 record.38.v3 wff_logbinop bi1 ax-mp alpha_1 ax-mp record.38.h0 ax-mp logbinopiff record.38.v4 record.38.v3
  wff_logbinop record.38.v0 quant_all record.38.v1 tvar record.38.v1 tvar binpred_equals wff_atom wff_quant ax-1 ax-mp alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.39.v0 $f var v33v0 $.
record.39.v1 $f var v33v1 $.
record.39.v2 $f var v33v2 $.
record.39.v3 $f term v33v3 $.
record.39.v4 $f var v33v4 $.
record.39.v5 $f term v33v5 $.
record.39.v6 $f var v33v6 $.
$d v33v6 v33v5 $.
$d v33v4 v33v3 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.39.h0 $e |- implies iff squarefree v33v3 forall v33v4 implies divides * v33v4 v33v4 v33v3 = v33v4 S 0 implies iff squarefree v33v5 forall v33v6 implies divides * v33v6 v33v6 v33v5 = v33v6 S 0 = S v33v1 v33v2 $.
record.39 $p |- forall v33v0 = S v33v1 v33v2 $=
  record.39.v2 tvar record.39.v1 tvar tsucc binpred_equals wff_atom record.39.v0 quant_all record.39.v1 tvar tsucc record.39.v2 tvar binpred_equals wff_atom wff_quant record.39.v1 tvar tsucc record.39.v2 tvar
  binpred_equals wff_atom record.39.v2 tvar record.39.v1 tvar tsucc binpred_equals wff_atom logbinopiff record.39.v6 quant_all logbinopimplies record.39.v6 tvar tzero tsucc binpred_equals wff_atom record.39.v6 tvar record.39.v6
  tvar binop_times tbinop record.39.v5 wff_divides wff_logbinop wff_quant record.39.v5 wff_squarefree wff_logbinop record.39.v1 tvar tsucc record.39.v2 tvar binpred_equals wff_atom record.39.v5 record.39.v6 df-squarefree logbinopiff record.39.v4
  quant_all logbinopimplies record.39.v4 tvar tzero tsucc binpred_equals wff_atom record.39.v4 tvar record.39.v4 tvar binop_times tbinop record.39.v3 wff_divides wff_logbinop wff_quant record.39.v3 wff_squarefree wff_logbinop logbinopimplies
  record.39.v1 tvar tsucc record.39.v2 tvar binpred_equals wff_atom logbinopiff record.39.v6 quant_all logbinopimplies record.39.v6 tvar tzero tsucc binpred_equals wff_atom record.39.v6 tvar record.39.v6 tvar binop_times
  tbinop record.39.v5 wff_divides wff_logbinop wff_quant record.39.v5 wff_squarefree wff_logbinop wff_logbinop record.39.v3 record.39.v4 df-squarefree record.39.h0 ax-mp ax-mp record.39.v1 tvar tsucc record.39.v2 tvar eq-sym ax-mp
  record.39.v0 record.39.v2 tvar record.39.v1 tvar tsucc binpred_equals wff_atom record.39.v1 tvar tsucc record.39.v2 tvar binpred_equals wff_atom record.39.v2 tvar record.39.v1 tvar tsucc eq-sym alpha_2
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 $.
record.40.v0 $f BINOP v33v0 $.
record.40.v1 $f term v33v1 $.
record.40.v2 $f term v33v2 $.
record.40.v3 $f term v33v3 $.
record.40.v4 $f term v33v4 $.
record.40.v5 $f term v33v5 $.
record.40.v6 $f term v33v6 $.
record.40.v7 $f term v33v7 $.
record.40.v8 $f term v33v8 $.
record.40.v9 $f term v33v9 $.
record.40.v10 $f term v33v10 $.
record.40.v11 $f var v33v11 $.
record.40.v12 $f term v33v12 $.
record.40.v13 $f wff v33v13 $.
$d v33v12 v33v11 $.
$d v33v11 v33v4 $.
$d v33v11 v33v3 $.
$d v33v11 v33v2 $.
$d v33v11 v33v1 $.
record.40.h0 $e |- implies iff ratbetween v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 and ratle v33v7 v33v8 v33v5 v33v6 ratle v33v5 v33v6 v33v9 v33v10 forall v33v11 implies = v33v11 v33v12 v33v13 $.
record.40.h1 $e |- iff v33v13 and = v33v1 v33v3 = v33v2 v33v4 $.
record.40 $p |- = v33v0 v33v1 v33v2 v33v0 v33v3 v33v4 $=
  logbinopand record.40.v2 record.40.v4 binpred_equals wff_atom record.40.v1 record.40.v3 binpred_equals wff_atom wff_logbinop record.40.v1 record.40.v2 record.40.v0 tbinop record.40.v3 record.40.v4 record.40.v0 tbinop binpred_equals wff_atom record.40.v11 quant_all
  logbinopimplies record.40.v13 record.40.v11 tvar record.40.v12 binpred_equals wff_atom wff_logbinop wff_quant logbinopand record.40.v2 record.40.v4 binpred_equals wff_atom record.40.v1 record.40.v3 binpred_equals wff_atom wff_logbinop logbinopiff logbinopand record.40.v5
  record.40.v6 record.40.v9 record.40.v10 wff_ratle record.40.v7 record.40.v8 record.40.v5 record.40.v6 wff_ratle wff_logbinop record.40.v5 record.40.v6 record.40.v7 record.40.v8 record.40.v9 record.40.v10 wff_ratbetween wff_logbinop record.40.v11 quant_all logbinopimplies record.40.v13
  record.40.v11 tvar record.40.v12 binpred_equals wff_atom wff_logbinop wff_quant record.40.v5 record.40.v6 record.40.v7 record.40.v8 record.40.v9 record.40.v10 df-ratbetween record.40.h0 ax-mp record.40.v12 record.40.v11 record.40.v13 logbinopand record.40.v2 record.40.v4
  binpred_equals wff_atom record.40.v1 record.40.v3 binpred_equals wff_atom wff_logbinop logbinopiff logbinopand record.40.v2 record.40.v4 binpred_equals wff_atom record.40.v1 record.40.v3 binpred_equals wff_atom wff_logbinop record.40.v13 wff_logbinop logbinopimplies logbinopiff
  logbinopand record.40.v2 record.40.v4 binpred_equals wff_atom record.40.v1 record.40.v3 binpred_equals wff_atom wff_logbinop record.40.v13 wff_logbinop record.40.v11 tvar record.40.v12 binpred_equals wff_atom wff_logbinop record.40.h1 logbinopiff logbinopand record.40.v2
  record.40.v4 binpred_equals wff_atom record.40.v1 record.40.v3 binpred_equals wff_atom wff_logbinop record.40.v13 wff_logbinop record.40.v11 tvar record.40.v12 binpred_equals wff_atom ax-1 ax-mp all_elim3 ax-mp record.40.v1 record.40.v3 record.40.v2
  record.40.v4 record.40.v0 eq-binop ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.41.v0 $f var v33v0 $.
record.41.v1 $f term v33v1 $.
record.41.v2 $f wff v33v2 $.
record.41.v3 $f wff v33v3 $.
record.41.v4 $f term v33v4 $.
$d v33v3 v33v0 $.
$d v33v1 v33v0 $.
record.41.h0 $e |- iff iff v33v2 v33v3 = v33v4 v33v4 $.
record.41 $p |- implies forall v33v0 implies = v33v0 v33v1 v33v2 v33v3 $=
  record.41.v1 record.41.v0 record.41.v2 record.41.v3 logbinopiff record.41.v3 record.41.v2 wff_logbinop logbinopimplies logbinopiff record.41.v3 record.41.v2 wff_logbinop record.41.v0 tvar record.41.v1 binpred_equals wff_atom wff_logbinop record.41.v4 record.41.v4 binpred_equals
  wff_atom logbinopiff record.41.v3 record.41.v2 wff_logbinop record.41.v4 eq-refl logbinopiff record.41.v4 record.41.v4 binpred_equals wff_atom logbinopiff record.41.v3 record.41.v2 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.41.v3 record.41.v2 wff_logbinop
  record.41.v4 record.41.v4 binpred_equals wff_atom wff_logbinop record.41.h0 logbinopiff record.41.v3 record.41.v2 wff_logbinop record.41.v4 record.41.v4 binpred_equals wff_atom bi2 ax-mp ax-mp logbinopiff record.41.v3 record.41.v2 wff_logbinop record.41.v0
  tvar record.41.v1 binpred_equals wff_atom ax-1 ax-mp all_elim3
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.42.v0 $f wff v33v0 $.
record.42.v1 $f var v33v1 $.
record.42.v2 $f term v33v2 $.
record.42.v3 $f wff v33v3 $.
record.42.v4 $f wff v33v4 $.
record.42.v5 $f var v33v5 $.
record.42.v6 $f term v33v6 $.
record.42.v7 $f QUANT v33v7 $.
record.42.v8 $f var v33v8 $.
record.42.v9 $f wff v33v9 $.
record.42.v10 $f wff v33v10 $.
record.42.v11 $f QUANT v33v11 $.
record.42.v12 $f var v33v12 $.
record.42.v13 $f QUANT v33v13 $.
record.42.v14 $f var v33v14 $.
$d v33v14 v33v2 $.
$d v33v14 v33v1 $.
$d v33v13 v33v1 $.
$d v33v12 v33v2 $.
$d v33v12 v33v1 $.
$d v33v11 v33v1 $.
$d v33v10 v33v5 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v7 v33v5 $.
$d v33v6 v33v5 $.
$d v33v4 v33v1 $.
$d v33v2 v33v1 $.
record.42.h0 $e |- implies = v33v1 v33v2 iff v33v3 v33v4 $.
record.42.h1 $e |- implies implies forall v33v5 implies = v33v5 v33v6 v33v7 v33v8 v33v9 v33v7 v33v8 v33v10 forall v33v1 implies = v33v1 v33v2 v33v11 v33v12 v33v13 v33v14 v33v3 $.
record.42.h2 $e |- implies v33v11 v33v12 v33v13 v33v14 v33v4 v33v0 $.
record.42.h3 $e |- iff v33v9 v33v10 $.
record.42 $p |- v33v0 $=
  record.42.v12 record.42.v11 record.42.v14 record.42.v13 record.42.v4 wff_quant wff_quant record.42.v0 record.42.v1 quant_all logbinopimplies record.42.v12 record.42.v11 record.42.v14 record.42.v13 record.42.v3 wff_quant wff_quant record.42.v1 tvar record.42.v2 binpred_equals
  wff_atom wff_logbinop wff_quant record.42.v12 record.42.v11 record.42.v14 record.42.v13 record.42.v4 wff_quant wff_quant logbinopimplies record.42.v8 record.42.v7 record.42.v10 wff_quant record.42.v5 quant_all logbinopimplies record.42.v8 record.42.v7 record.42.v9 wff_quant
  record.42.v5 tvar record.42.v6 binpred_equals wff_atom wff_logbinop wff_quant wff_logbinop record.42.v1 quant_all logbinopimplies record.42.v12 record.42.v11 record.42.v14 record.42.v13 record.42.v3 wff_quant wff_quant record.42.v1 tvar record.42.v2 binpred_equals
  wff_atom wff_logbinop wff_quant record.42.v6 record.42.v5 record.42.v8 record.42.v7 record.42.v9 wff_quant record.42.v8 record.42.v7 record.42.v10 wff_quant record.42.v8 record.42.v7 record.42.v5 tvar record.42.v6 binpred_equals wff_atom record.42.v9 record.42.v10
  logbinopiff record.42.v10 record.42.v9 wff_logbinop logbinopimplies logbinopiff record.42.v10 record.42.v9 wff_logbinop record.42.v5 tvar record.42.v6 binpred_equals wff_atom wff_logbinop record.42.h3 logbinopiff record.42.v10 record.42.v9 wff_logbinop record.42.v5 tvar
  record.42.v6 binpred_equals wff_atom ax-1 ax-mp alpha_1 all_elim3 record.42.h1 ax-mp record.42.v2 record.42.v1 record.42.v12 record.42.v11 record.42.v14 record.42.v13 record.42.v3 wff_quant wff_quant record.42.v12 record.42.v11 record.42.v14 record.42.v13
  record.42.v4 wff_quant wff_quant record.42.v12 record.42.v11 record.42.v1 tvar record.42.v2 binpred_equals wff_atom record.42.v14 record.42.v13 record.42.v3 wff_quant record.42.v14 record.42.v13 record.42.v4 wff_quant record.42.v14 record.42.v13 record.42.v1 tvar
  record.42.v2 binpred_equals wff_atom record.42.v3 record.42.v4 record.42.h0 alpha_1 alpha_1 all_elim3 ax-mp record.42.h2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.43.v0 $f wff v33v0 $.
record.43.v1 $f QUANT v33v1 $.
record.43.v2 $f var v33v2 $.
record.43.v3 $f term v33v3 $.
record.43.v4 $f term v33v4 $.
record.43.v5 $f term v33v5 $.
record.43.v6 $f term v33v6 $.
record.43.v7 $f term v33v7 $.
record.43.v8 $f term v33v8 $.
record.43.v9 $f wff v33v9 $.
$d v33v9 v33v2 $.
record.43.h0 $e |- v33v9 $.
record.43 $p |- implies v33v0 iff v33v1 v33v2 ratsub v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v1 v33v2 ratadd v33v5 v33v6 v33v7 v33v8 v33v3 v33v4 $=
  logbinopiff record.43.v2 record.43.v1 record.43.v5 record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd wff_quant record.43.v2 record.43.v1 record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub wff_quant wff_logbinop
  logbinopimplies logbinopiff record.43.v2 record.43.v1 record.43.v5 record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd wff_quant record.43.v2 record.43.v1 record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub wff_quant
  wff_logbinop record.43.v0 wff_logbinop record.43.v9 logbinopiff record.43.v2 record.43.v1 record.43.v5 record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd wff_quant record.43.v2 record.43.v1 record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7
  record.43.v8 wff_ratsub wff_quant wff_logbinop record.43.h0 record.43.v2 record.43.v1 record.43.v9 record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub record.43.v5 record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd
  logbinopiff record.43.v5 record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub wff_logbinop logbinopimplies logbinopiff record.43.v5 record.43.v6 record.43.v7 record.43.v8
  record.43.v3 record.43.v4 wff_ratadd record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub wff_logbinop record.43.v9 wff_logbinop record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 df-ratsub logbinopiff record.43.v5
  record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub wff_logbinop record.43.v9 ax-1 ax-mp alpha_1 ax-mp logbinopiff record.43.v2 record.43.v1
  record.43.v5 record.43.v6 record.43.v7 record.43.v8 record.43.v3 record.43.v4 wff_ratadd wff_quant record.43.v2 record.43.v1 record.43.v3 record.43.v4 record.43.v5 record.43.v6 record.43.v7 record.43.v8 wff_ratsub wff_quant wff_logbinop record.43.v0 ax-1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.44.v0 $f wff v33v0 $.
record.44.v1 $f term v33v1 $.
record.44.v2 $f term v33v2 $.
record.44.v3 $f term v33v3 $.
record.44.v4 $f term v33v4 $.
record.44.v5 $f term v33v5 $.
record.44.v6 $f term v33v6 $.
record.44.v7 $f var v33v7 $.
record.44.v8 $f var v33v8 $.
$d v33v8 v33v6 $.
$d v33v8 v33v4 $.
$d v33v7 v33v6 $.
$d v33v7 v33v4 $.
record.44.h0 $e |- and = v33v1 v33v2 = v33v2 v33v3 $.
record.44.h1 $e |- implies and = v33v1 v33v2 = v33v2 v33v3 and = v33v4 v33v5 = v33v5 v33v6 $.
record.44.h2 $e |- implies forall v33v7 forall v33v8 = S v33v4 S v33v6 implies = v33v4 v33v6 v33v0 $.
record.44 $p |- v33v0 $=
  record.44.v4 record.44.v6 binpred_equals wff_atom record.44.v0 logbinopand record.44.v5 record.44.v6 binpred_equals wff_atom record.44.v4 record.44.v5 binpred_equals wff_atom wff_logbinop record.44.v4 record.44.v6 binpred_equals wff_atom logbinopand record.44.v2 record.44.v3
  binpred_equals wff_atom record.44.v1 record.44.v2 binpred_equals wff_atom wff_logbinop logbinopand record.44.v5 record.44.v6 binpred_equals wff_atom record.44.v4 record.44.v5 binpred_equals wff_atom wff_logbinop record.44.h0 record.44.h1 ax-mp record.44.v4 record.44.v5
  record.44.v6 eq-trans ax-mp record.44.v7 quant_all record.44.v8 quant_all record.44.v4 tsucc record.44.v6 tsucc binpred_equals wff_atom wff_quant wff_quant logbinopimplies record.44.v0 record.44.v4 record.44.v6 binpred_equals wff_atom wff_logbinop
  record.44.v4 record.44.v6 binpred_equals wff_atom record.44.v7 quant_all record.44.v8 quant_all record.44.v4 tsucc record.44.v6 tsucc binpred_equals wff_atom wff_quant wff_quant logbinopand record.44.v5 record.44.v6 binpred_equals wff_atom record.44.v4
  record.44.v5 binpred_equals wff_atom wff_logbinop record.44.v4 record.44.v6 binpred_equals wff_atom logbinopand record.44.v2 record.44.v3 binpred_equals wff_atom record.44.v1 record.44.v2 binpred_equals wff_atom wff_logbinop logbinopand record.44.v5 record.44.v6 binpred_equals
  wff_atom record.44.v4 record.44.v5 binpred_equals wff_atom wff_logbinop record.44.h0 record.44.h1 ax-mp record.44.v4 record.44.v5 record.44.v6 eq-trans ax-mp record.44.v7 record.44.v4 record.44.v6 binpred_equals wff_atom record.44.v8 quant_all record.44.v4
  tsucc record.44.v6 tsucc binpred_equals wff_atom wff_quant record.44.v8 record.44.v4 record.44.v6 binpred_equals wff_atom record.44.v4 tsucc record.44.v6 tsucc binpred_equals wff_atom record.44.v4 record.44.v6 eq-suc alpha_2 alpha_2
  ax-mp record.44.h2 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.45.v0 $f var v33v0 $.
record.45.v1 $f wff v33v1 $.
record.45.v2 $f var v33v2 $.
record.45.v3 $f var v33v3 $.
record.45.v4 $f var v33v4 $.
record.45.v5 $f wff v33v5 $.
record.45.v6 $f wff v33v6 $.
record.45.v7 $f wff v33v7 $.
$d v33v4 v33v1 $.
$d v33v3 v33v1 $.
$d v33v2 v33v1 $.
$d v33v0 v33v6 $.
$d v33v0 v33v7 $.
record.45 $p |- forall v33v0 implies v33v1 forall v33v2 forall v33v3 forall v33v4 implies v33v5 v33v1 $=
  logbinopimplies logbinopimplies record.45.v6 record.45.v7 wff_logbinop record.45.v6 wff_logbinop record.45.v0 quant_all logbinopimplies record.45.v2 quant_all record.45.v3 quant_all record.45.v4 quant_all logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant wff_quant
  wff_quant record.45.v1 wff_logbinop wff_quant record.45.v6 record.45.v7 ax-1 record.45.v0 logbinopimplies logbinopimplies record.45.v6 record.45.v7 wff_logbinop record.45.v6 wff_logbinop logbinopimplies record.45.v2 quant_all record.45.v3 quant_all record.45.v4 quant_all
  logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant wff_quant wff_quant record.45.v1 wff_logbinop logbinopimplies record.45.v2 quant_all record.45.v3 quant_all record.45.v4 quant_all logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant wff_quant
  wff_quant record.45.v1 wff_logbinop logbinopimplies logbinopimplies record.45.v2 quant_all record.45.v3 quant_all record.45.v4 quant_all logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant wff_quant wff_quant record.45.v1 wff_logbinop logbinopimplies logbinopimplies
  record.45.v6 record.45.v7 wff_logbinop record.45.v6 wff_logbinop wff_logbinop record.45.v2 record.45.v1 record.45.v3 quant_all record.45.v4 quant_all logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant wff_quant record.45.v3 record.45.v1 record.45.v4 quant_all
  logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant record.45.v4 record.45.v1 logbinopimplies record.45.v1 record.45.v5 wff_logbinop record.45.v1 record.45.v5 ax-1 alpha_2 alpha_2 alpha_2 logbinopimplies record.45.v2 quant_all record.45.v3 quant_all
  record.45.v4 quant_all logbinopimplies record.45.v1 record.45.v5 wff_logbinop wff_quant wff_quant wff_quant record.45.v1 wff_logbinop logbinopimplies logbinopimplies record.45.v6 record.45.v7 wff_logbinop record.45.v6 wff_logbinop ax-1 ax-mp alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.46.v0 $f var v33v0 $.
record.46.v1 $f var v33v1 $.
record.46.v2 $f wff v33v2 $.
record.46.v3 $f wff v33v3 $.
record.46.v4 $f term v33v4 $.
record.46.v5 $f term v33v5 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
record.46.h0 $e |- implies implies = v33v4 v33v5 = v33v5 v33v4 implies not v33v3 not v33v2 $.
record.46 $p |- forall v33v0 forall v33v1 implies v33v2 v33v3 $=
  logbinopimplies record.46.v2 wff_not record.46.v3 wff_not wff_logbinop record.46.v0 quant_all record.46.v1 quant_all logbinopimplies record.46.v3 record.46.v2 wff_logbinop wff_quant wff_quant logbinopimplies record.46.v5 record.46.v4 binpred_equals wff_atom record.46.v4
  record.46.v5 binpred_equals wff_atom wff_logbinop logbinopimplies record.46.v2 wff_not record.46.v3 wff_not wff_logbinop record.46.v4 record.46.v5 eq-sym record.46.h0 ax-mp record.46.v0 logbinopimplies record.46.v2 wff_not record.46.v3 wff_not wff_logbinop
  record.46.v1 quant_all logbinopimplies record.46.v3 record.46.v2 wff_logbinop wff_quant record.46.v1 logbinopimplies record.46.v2 wff_not record.46.v3 wff_not wff_logbinop logbinopimplies record.46.v3 record.46.v2 wff_logbinop record.46.v3 record.46.v2 ax-3 alpha_2
  alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.47.v0 $f term v33v0 $.
record.47.v1 $f term v33v1 $.
record.47.v2 $f wff v33v2 $.
record.47.v3 $f term v33v3 $.
record.47.v4 $f term v33v4 $.
record.47.v5 $f term v33v5 $.
record.47.v6 $f var v33v6 $.
record.47.v7 $f term v33v7 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v6 v33v3 $.
record.47.h0 $e |- v33v2 $.
record.47.h1 $e |- implies v33v2 and = v33v3 v33v4 = v33v4 v33v5 $.
record.47.h2 $e |- implies forall v33v6 = v33v3 v33v5 and = v33v0 v33v7 = v33v7 v33v1 $.
record.47 $p |- = v33v0 v33v1 $=
  logbinopand record.47.v7 record.47.v1 binpred_equals wff_atom record.47.v0 record.47.v7 binpred_equals wff_atom wff_logbinop record.47.v0 record.47.v1 binpred_equals wff_atom record.47.v6 quant_all record.47.v3 record.47.v5 binpred_equals wff_atom wff_quant logbinopand
  record.47.v7 record.47.v1 binpred_equals wff_atom record.47.v0 record.47.v7 binpred_equals wff_atom wff_logbinop logbinopand record.47.v4 record.47.v5 binpred_equals wff_atom record.47.v3 record.47.v4 binpred_equals wff_atom wff_logbinop record.47.v6 quant_all record.47.v3
  record.47.v5 binpred_equals wff_atom wff_quant record.47.v2 logbinopand record.47.v4 record.47.v5 binpred_equals wff_atom record.47.v3 record.47.v4 binpred_equals wff_atom wff_logbinop record.47.h0 record.47.h1 ax-mp record.47.v6 logbinopand record.47.v4 record.47.v5
  binpred_equals wff_atom record.47.v3 record.47.v4 binpred_equals wff_atom wff_logbinop record.47.v3 record.47.v5 binpred_equals wff_atom record.47.v3 record.47.v4 record.47.v5 eq-trans alpha_2 ax-mp record.47.h2 ax-mp record.47.v0 record.47.v7 record.47.v1
  eq-trans ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 $.
record.48.v0 $f wff v33v0 $.
record.48.v1 $f term v33v1 $.
record.48.v2 $f term v33v2 $.
record.48.v3 $f QUANT v33v3 $.
record.48.v4 $f var v33v4 $.
record.48.v5 $f QUANT v33v5 $.
record.48.v6 $f var v33v6 $.
record.48.v7 $f wff v33v7 $.
record.48.v8 $f wff v33v8 $.
record.48.v9 $f var v33v9 $.
record.48.v10 $f wff v33v10 $.
record.48.v11 $f wff v33v11 $.
record.48.v12 $f QUANT v33v12 $.
record.48.v13 $f var v33v13 $.
record.48.v14 $f wff v33v14 $.
record.48.v15 $f wff v33v15 $.
$d v33v13 v33v9 $.
$d v33v6 v33v2 $.
$d v33v6 v33v14 $.
$d v33v6 v33v15 $.
$d v33v4 v33v2 $.
$d v33v4 v33v14 $.
$d v33v4 v33v15 $.
record.48.h0 $e |- implies implies = v33v1 v33v2 iff v33v3 v33v4 v33v5 v33v6 v33v7 v33v3 v33v4 v33v5 v33v6 v33v8 implies = v33v9 v33v9 iff v33v10 v33v11 $.
record.48.h1 $e |- implies iff v33v12 v33v13 v33v10 v33v12 v33v13 v33v11 v33v0 $.
record.48.h2 $e |- iff v33v7 v33v8 $.
record.48 $p |- v33v0 $=
  logbinopiff record.48.v13 record.48.v12 record.48.v11 wff_quant record.48.v13 record.48.v12 record.48.v10 wff_quant wff_logbinop record.48.v0 record.48.v9 tvar record.48.v9 tvar binpred_equals wff_atom logbinopiff record.48.v13 record.48.v12 record.48.v11 wff_quant
  record.48.v13 record.48.v12 record.48.v10 wff_quant wff_logbinop record.48.v9 tvar eq-refl record.48.v13 record.48.v12 record.48.v9 tvar record.48.v9 tvar binpred_equals wff_atom record.48.v10 record.48.v11 logbinopimplies logbinopiff record.48.v4 record.48.v3
  record.48.v6 record.48.v5 record.48.v8 wff_quant wff_quant record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v7 wff_quant wff_quant wff_logbinop record.48.v1 record.48.v2 binpred_equals wff_atom wff_logbinop logbinopimplies logbinopiff record.48.v11 record.48.v10
  wff_logbinop record.48.v9 tvar record.48.v9 tvar binpred_equals wff_atom wff_logbinop logbinopiff record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v8 wff_quant wff_quant record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v7 wff_quant
  wff_quant wff_logbinop logbinopimplies logbinopiff record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v8 wff_quant wff_quant record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v7 wff_quant wff_quant wff_logbinop record.48.v1 record.48.v2 binpred_equals
  wff_atom wff_logbinop logbinopimplies logbinopimplies record.48.v14 record.48.v15 wff_logbinop record.48.v14 wff_logbinop logbinopiff record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v8 wff_quant wff_quant record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v7
  wff_quant wff_quant wff_logbinop record.48.v14 record.48.v15 ax-1 record.48.v4 record.48.v3 logbinopimplies logbinopimplies record.48.v14 record.48.v15 wff_logbinop record.48.v14 wff_logbinop record.48.v6 record.48.v5 record.48.v7 wff_quant record.48.v6 record.48.v5 record.48.v8
  wff_quant record.48.v6 record.48.v5 logbinopimplies logbinopimplies record.48.v14 record.48.v15 wff_logbinop record.48.v14 wff_logbinop record.48.v7 record.48.v8 logbinopiff record.48.v8 record.48.v7 wff_logbinop logbinopimplies logbinopiff record.48.v8 record.48.v7 wff_logbinop logbinopimplies
  logbinopimplies record.48.v14 record.48.v15 wff_logbinop record.48.v14 wff_logbinop wff_logbinop record.48.h2 logbinopiff record.48.v8 record.48.v7 wff_logbinop logbinopimplies logbinopimplies record.48.v14 record.48.v15 wff_logbinop record.48.v14 wff_logbinop ax-1 ax-mp alpha_1
  alpha_1 ax-mp logbinopiff record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v8 wff_quant wff_quant record.48.v4 record.48.v3 record.48.v6 record.48.v5 record.48.v7 wff_quant wff_quant wff_logbinop record.48.v1 record.48.v2 binpred_equals wff_atom
  ax-1 ax-mp record.48.h0 ax-mp alpha_1 ax-mp record.48.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.49.v0 $f var v33v0 $.
record.49.v1 $f var v33v1 $.
record.49.v2 $f wff v33v2 $.
record.49.v3 $f var v33v3 $.
record.49.v4 $f term v33v4 $.
record.49.v5 $f term v33v5 $.
$d v33v5 v33v3 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v4 v33v3 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
record.49.h0 $e |- implies = v33v3 v33v4 iff = v33v5 v33v5 v33v2 $.
record.49 $p |- forall v33v0 forall v33v1 v33v2 $=
  record.49.v3 quant_all logbinopimplies record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v3 tvar record.49.v4 binpred_equals wff_atom wff_logbinop wff_quant record.49.v0 quant_all record.49.v1 quant_all record.49.v2 wff_quant wff_quant record.49.v3
  quant_all record.49.v5 record.49.v5 binpred_equals wff_atom wff_quant record.49.v3 quant_all logbinopimplies record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v3 tvar record.49.v4 binpred_equals wff_atom wff_logbinop wff_quant record.49.v5 record.49.v5
  binpred_equals wff_atom record.49.v3 quant_all record.49.v5 record.49.v5 binpred_equals wff_atom wff_quant record.49.v5 eq-refl record.49.v3 record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v5 record.49.v5
  eq-sym alpha_2 ax-mp record.49.v4 record.49.v3 record.49.v5 record.49.v5 binpred_equals wff_atom all_elim ax-mp record.49.v0 record.49.v3 quant_all logbinopimplies record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v3 tvar record.49.v4
  binpred_equals wff_atom wff_logbinop wff_quant record.49.v1 quant_all record.49.v2 wff_quant record.49.v1 record.49.v3 quant_all logbinopimplies record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v3 tvar record.49.v4 binpred_equals wff_atom wff_logbinop
  wff_quant record.49.v2 record.49.v4 record.49.v3 record.49.v5 record.49.v5 binpred_equals wff_atom record.49.v2 record.49.h0 all_elim3 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.50.v0 $f var v33v0 $.
record.50.v1 $f term v33v1 $.
record.50.v2 $f wff v33v2 $.
record.50.v3 $f QUANT v33v3 $.
record.50.v4 $f var v33v4 $.
record.50.v5 $f wff v33v5 $.
record.50.v6 $f wff v33v6 $.
record.50.v7 $f var v33v7 $.
record.50.v8 $f term v33v8 $.
record.50.v9 $f term v33v9 $.
$d v33v9 v33v7 $.
$d v33v8 v33v7 $.
$d v33v6 v33v0 $.
$d v33v5 v33v0 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v1 v33v0 $.
record.50.h0 $e |- implies forall v33v7 implies = v33v7 v33v8 = v33v9 v33v9 implies = v33v0 v33v1 iff v33v2 iff v33v5 v33v6 $.
record.50 $p |- implies forall v33v0 implies = v33v0 v33v1 v33v2 iff v33v3 v33v4 v33v5 v33v3 v33v4 v33v6 $=
  record.50.v4 record.50.v3 record.50.v0 quant_all logbinopimplies record.50.v2 record.50.v0 tvar record.50.v1 binpred_equals wff_atom wff_logbinop wff_quant record.50.v5 record.50.v6 record.50.v1 record.50.v0 record.50.v2 logbinopiff record.50.v6 record.50.v5 wff_logbinop
  record.50.v7 quant_all logbinopimplies record.50.v9 record.50.v9 binpred_equals wff_atom record.50.v7 tvar record.50.v8 binpred_equals wff_atom wff_logbinop wff_quant logbinopimplies logbinopiff logbinopiff record.50.v6 record.50.v5 wff_logbinop record.50.v2 wff_logbinop
  record.50.v0 tvar record.50.v1 binpred_equals wff_atom wff_logbinop record.50.v7 quant_all record.50.v9 record.50.v9 binpred_equals wff_atom wff_quant record.50.v7 quant_all logbinopimplies record.50.v9 record.50.v9 binpred_equals wff_atom record.50.v7 tvar
  record.50.v8 binpred_equals wff_atom wff_logbinop wff_quant record.50.v9 record.50.v9 binpred_equals wff_atom record.50.v7 quant_all record.50.v9 record.50.v9 binpred_equals wff_atom wff_quant record.50.v9 eq-refl record.50.v7 record.50.v9 record.50.v9 binpred_equals
  wff_atom record.50.v9 record.50.v9 binpred_equals wff_atom record.50.v9 record.50.v9 eq-sym alpha_2 ax-mp record.50.v8 record.50.v7 record.50.v9 record.50.v9 binpred_equals wff_atom all_elim ax-mp record.50.h0 ax-mp all_elim3 alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.51.v0 $f var v33v0 $.
record.51.v1 $f QUANT v33v1 $.
record.51.v2 $f var v33v2 $.
record.51.v3 $f wff v33v3 $.
record.51.v4 $f var v33v4 $.
record.51.v5 $f var v33v5 $.
record.51.v6 $f QUANT v33v6 $.
record.51.v7 $f var v33v7 $.
record.51.v8 $f var v33v8 $.
record.51.v9 $f term v33v9 $.
record.51.v10 $f wff v33v10 $.
$d v33v10 v33v5 $.
$d v33v10 v33v4 $.
$d v33v10 v33v0 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v5 $.
$d v33v9 v33v4 $.
$d v33v9 v33v2 $.
$d v33v9 v33v0 $.
$d v33v8 v33v7 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v8 v33v4 $.
$d v33v8 v33v3 $.
$d v33v8 v33v2 $.
$d v33v8 v33v1 $.
$d v33v8 v33v0 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.51.h0 $e |- implies forall v33v4 forall v33v5 v33v6 v33v7 v33v3 forall v33v8 implies = v33v8 v33v9 v33v1 v33v2 v33v10 $.
record.51.h1 $e |- iff v33v10 v33v3 $.
record.51.h2 $e |- forall v33v8 implies = v33v8 v33v9 v33v6 v33v7 v33v10 $.
record.51 $p |- forall v33v0 v33v1 v33v2 v33v3 $=
  record.51.v8 quant_all logbinopimplies record.51.v2 record.51.v1 record.51.v10 wff_quant record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop wff_quant record.51.v0 quant_all record.51.v2 record.51.v1 record.51.v3 wff_quant wff_quant record.51.v4
  quant_all record.51.v5 quant_all record.51.v7 record.51.v6 record.51.v3 wff_quant wff_quant wff_quant record.51.v8 quant_all logbinopimplies record.51.v2 record.51.v1 record.51.v10 wff_quant record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop
  wff_quant record.51.v8 quant_all logbinopimplies record.51.v7 record.51.v6 record.51.v10 wff_quant record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop wff_quant record.51.v4 quant_all record.51.v5 quant_all record.51.v7 record.51.v6 record.51.v3
  wff_quant wff_quant wff_quant record.51.h2 record.51.v4 record.51.v8 quant_all logbinopimplies record.51.v7 record.51.v6 record.51.v10 wff_quant record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop wff_quant record.51.v5 quant_all record.51.v7
  record.51.v6 record.51.v3 wff_quant wff_quant record.51.v5 record.51.v8 quant_all logbinopimplies record.51.v7 record.51.v6 record.51.v10 wff_quant record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop wff_quant record.51.v7 record.51.v6 record.51.v3
  wff_quant record.51.v9 record.51.v8 record.51.v7 record.51.v6 record.51.v10 wff_quant record.51.v7 record.51.v6 record.51.v3 wff_quant record.51.v7 record.51.v6 record.51.v8 tvar record.51.v9 binpred_equals wff_atom record.51.v10 record.51.v3 logbinopiff record.51.v3
  record.51.v10 wff_logbinop logbinopimplies logbinopiff record.51.v3 record.51.v10 wff_logbinop record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop record.51.h1 logbinopiff record.51.v3 record.51.v10 wff_logbinop record.51.v8 tvar record.51.v9 binpred_equals
  wff_atom ax-1 ax-mp alpha_1 all_elim3 alpha_2 alpha_2 ax-mp record.51.h0 ax-mp record.51.v0 record.51.v8 quant_all logbinopimplies record.51.v2 record.51.v1 record.51.v10 wff_quant record.51.v8 tvar record.51.v9 binpred_equals
  wff_atom wff_logbinop wff_quant record.51.v2 record.51.v1 record.51.v3 wff_quant record.51.v9 record.51.v8 record.51.v2 record.51.v1 record.51.v10 wff_quant record.51.v2 record.51.v1 record.51.v3 wff_quant record.51.v2 record.51.v1 record.51.v8 tvar record.51.v9
  binpred_equals wff_atom record.51.v10 record.51.v3 logbinopiff record.51.v3 record.51.v10 wff_logbinop logbinopimplies logbinopiff record.51.v3 record.51.v10 wff_logbinop record.51.v8 tvar record.51.v9 binpred_equals wff_atom wff_logbinop record.51.h1 logbinopiff record.51.v3
  record.51.v10 wff_logbinop record.51.v8 tvar record.51.v9 binpred_equals wff_atom ax-1 ax-mp alpha_1 all_elim3 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.52.v0 $f wff v33v0 $.
record.52.v1 $f wff v33v1 $.
record.52.v2 $f wff v33v2 $.
record.52.v3 $f wff v33v3 $.
record.52.v4 $f var v33v4 $.
record.52.v5 $f term v33v5 $.
record.52.v6 $f term v33v6 $.
record.52.v7 $f term v33v7 $.
record.52.v8 $f term v33v8 $.
record.52.v9 $f var v33v9 $.
record.52.v10 $f var v33v10 $.
record.52.v11 $f BINPRED v33v11 $.
$d v33v10 v33v8 $.
$d v33v10 v33v7 $.
$d v33v10 v33v6 $.
$d v33v10 v33v5 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v9 v33v5 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
record.52.h0 $e |- v33v1 $.
record.52.h1 $e |- implies implies implies v33v2 v33v3 forall v33v4 implies implies v33v3 v33v2 iff v33v2 v33v3 implies v33v1 and = v33v5 v33v6 = v33v7 v33v8 $.
record.52.h2 $e |- implies forall v33v9 forall v33v10 iff v33v11 v33v5 v33v7 v33v11 v33v6 v33v8 v33v0 $.
record.52 $p |- v33v0 $=
  record.52.v9 quant_all record.52.v10 quant_all logbinopiff record.52.v6 record.52.v8 record.52.v11 wff_atom record.52.v5 record.52.v7 record.52.v11 wff_atom wff_logbinop wff_quant wff_quant record.52.v0 logbinopand record.52.v7 record.52.v8 binpred_equals wff_atom
  record.52.v5 record.52.v6 binpred_equals wff_atom wff_logbinop record.52.v9 quant_all record.52.v10 quant_all logbinopiff record.52.v6 record.52.v8 record.52.v11 wff_atom record.52.v5 record.52.v7 record.52.v11 wff_atom wff_logbinop wff_quant wff_quant record.52.v1
  logbinopand record.52.v7 record.52.v8 binpred_equals wff_atom record.52.v5 record.52.v6 binpred_equals wff_atom wff_logbinop record.52.h0 logbinopimplies record.52.v4 quant_all logbinopimplies logbinopiff record.52.v3 record.52.v2 wff_logbinop logbinopimplies record.52.v2 record.52.v3
  wff_logbinop wff_logbinop wff_quant logbinopimplies record.52.v3 record.52.v2 wff_logbinop wff_logbinop logbinopimplies logbinopand record.52.v7 record.52.v8 binpred_equals wff_atom record.52.v5 record.52.v6 binpred_equals wff_atom wff_logbinop record.52.v1 wff_logbinop record.52.v4
  logbinopimplies record.52.v3 record.52.v2 wff_logbinop logbinopimplies logbinopiff record.52.v3 record.52.v2 wff_logbinop logbinopimplies record.52.v2 record.52.v3 wff_logbinop wff_logbinop record.52.v2 record.52.v3 bi3 alpha_2 record.52.h1 ax-mp ax-mp record.52.v9
  logbinopand record.52.v7 record.52.v8 binpred_equals wff_atom record.52.v5 record.52.v6 binpred_equals wff_atom wff_logbinop record.52.v10 quant_all logbinopiff record.52.v6 record.52.v8 record.52.v11 wff_atom record.52.v5 record.52.v7 record.52.v11 wff_atom wff_logbinop
  wff_quant record.52.v10 logbinopand record.52.v7 record.52.v8 binpred_equals wff_atom record.52.v5 record.52.v6 binpred_equals wff_atom wff_logbinop logbinopiff record.52.v6 record.52.v8 record.52.v11 wff_atom record.52.v5 record.52.v7 record.52.v11 wff_atom wff_logbinop
  record.52.v5 record.52.v6 record.52.v7 record.52.v8 record.52.v11 eq-congr alpha_2 alpha_2 ax-mp record.52.h2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.53.v0 $f wff v33v0 $.
record.53.v1 $f wff v33v1 $.
record.53.v2 $f wff v33v2 $.
record.53.v3 $f var v33v3 $.
record.53.h0 $e |- v33v1 $.
record.53.h1 $e |- v33v2 $.
record.53.h2 $e |- implies not = 0 S v33v3 implies v33v1 implies v33v2 v33v0 $.
record.53 $p |- v33v0 $=
  record.53.v2 record.53.v0 record.53.h1 record.53.v1 logbinopimplies record.53.v0 record.53.v2 wff_logbinop record.53.h0 tzero record.53.v3 tvar tsucc binpred_equals wff_atom wff_not logbinopimplies logbinopimplies record.53.v0 record.53.v2 wff_logbinop record.53.v1
  wff_logbinop record.53.v3 pa_ax1 record.53.h2 ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.54.v0 $f var v33v0 $.
record.54.v1 $f QUANT v33v1 $.
record.54.v2 $f var v33v2 $.
record.54.v3 $f wff v33v3 $.
record.54.v4 $f var v33v4 $.
record.54.v5 $f wff v33v5 $.
record.54.v6 $f wff v33v6 $.
record.54.v7 $f wff v33v7 $.
record.54.v8 $f wff v33v8 $.
record.54.v9 $f wff v33v9 $.
$d v33v5 v33v2 $.
$d v33v5 v33v0 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v4 v33v0 $.
$d v33v4 v33v8 $.
$d v33v4 v33v9 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v2 v33v8 $.
$d v33v2 v33v9 $.
record.54.h0 $e |- implies implies v33v6 implies v33v7 v33v6 iff v33v3 v33v5 $.
record.54 $p |- forall v33v0 iff v33v1 v33v2 v33v3 v33v1 v33v4 v33v5 $=
  record.54.v2 quant_all record.54.v4 quant_all logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.54.v0 quant_all logbinopiff record.54.v4
  record.54.v1 record.54.v5 wff_quant record.54.v2 record.54.v1 record.54.v3 wff_quant wff_logbinop wff_quant logbinopimplies logbinopimplies record.54.v8 record.54.v9 wff_logbinop record.54.v8 wff_logbinop record.54.v2 quant_all record.54.v4 quant_all logbinopimplies logbinopiff
  record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop wff_quant wff_quant record.54.v8 record.54.v9 ax-1 record.54.v2 logbinopimplies logbinopimplies record.54.v8 record.54.v9 wff_logbinop record.54.v8
  wff_logbinop record.54.v4 quant_all logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop wff_quant record.54.v4 logbinopimplies logbinopimplies record.54.v8 record.54.v9 wff_logbinop
  record.54.v8 wff_logbinop logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4
  tvar binpred_equals wff_atom wff_logbinop logbinopimplies logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop logbinopimplies logbinopimplies record.54.v8 record.54.v9 wff_logbinop
  record.54.v8 wff_logbinop wff_logbinop logbinopiff record.54.v5 record.54.v3 wff_logbinop logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop logbinopimplies logbinopimplies record.54.v6
  record.54.v7 wff_logbinop record.54.v6 wff_logbinop logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v6 record.54.v7 ax-1 record.54.h0 ax-mp logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals
  wff_atom ax-1 ax-mp logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop logbinopimplies logbinopimplies record.54.v8 record.54.v9 wff_logbinop record.54.v8 wff_logbinop
  ax-1 ax-mp alpha_2 alpha_2 ax-mp record.54.v0 record.54.v2 quant_all record.54.v4 quant_all logbinopimplies logbinopiff record.54.v5 record.54.v3 wff_logbinop record.54.v2 tvar record.54.v4 tvar binpred_equals wff_atom wff_logbinop
  wff_quant wff_quant logbinopiff record.54.v4 record.54.v1 record.54.v5 wff_quant record.54.v2 record.54.v1 record.54.v3 wff_quant wff_logbinop record.54.v2 record.54.v4 record.54.v1 record.54.v3 record.54.v5 alpha_3 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.55.v0 $f var v33v0 $.
record.55.v1 $f QUANT v33v1 $.
record.55.v2 $f var v33v2 $.
record.55.v3 $f QUANT v33v3 $.
record.55.v4 $f var v33v4 $.
record.55.v5 $f term v33v5 $.
record.55.v6 $f term v33v6 $.
record.55.v7 $f term v33v7 $.
record.55.v8 $f term v33v8 $.
record.55.v9 $f var v33v9 $.
record.55.v10 $f var v33v10 $.
record.55.v11 $f wff v33v11 $.
record.55.v12 $f wff v33v12 $.
$d v33v10 v33v9 $.
$d v33v10 v33v8 $.
$d v33v10 v33v7 $.
$d v33v10 v33v6 $.
$d v33v10 v33v5 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v9 v33v5 $.
$d v33v4 v33v11 $.
$d v33v4 v33v12 $.
$d v33v2 v33v11 $.
$d v33v2 v33v12 $.
$d v33v0 v33v11 $.
$d v33v0 v33v12 $.
record.55 $p |- forall v33v0 iff v33v1 v33v2 v33v3 v33v4 nthrootlower v33v5 v33v6 v33v7 v33v8 v33v1 v33v2 v33v3 v33v4 and positive v33v6 and positive v33v8 exists v33v9 exists v33v10 and pow v33v7 v33v6 v33v9 and pow v33v8 v33v6 v33v10 < v33v9 * v33v5 v33v10 $=
  logbinopimplies logbinopimplies record.55.v11 record.55.v12 wff_logbinop record.55.v11 wff_logbinop record.55.v0 quant_all logbinopiff record.55.v2 record.55.v1 record.55.v4 record.55.v3 logbinopand logbinopand record.55.v9 quant_ex record.55.v10 quant_ex logbinopand logbinopand
  record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than wff_atom record.55.v8 record.55.v6 record.55.v10 tvar wff_pow wff_logbinop record.55.v7 record.55.v6 record.55.v9 tvar wff_pow wff_logbinop wff_quant
  wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop wff_quant wff_quant record.55.v2 record.55.v1 record.55.v4 record.55.v3 record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower wff_quant wff_quant wff_logbinop wff_quant
  record.55.v11 record.55.v12 ax-1 record.55.v0 logbinopimplies logbinopimplies record.55.v11 record.55.v12 wff_logbinop record.55.v11 wff_logbinop logbinopiff record.55.v2 record.55.v1 record.55.v4 record.55.v3 logbinopand logbinopand record.55.v9 quant_ex record.55.v10 quant_ex
  logbinopand logbinopand record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than wff_atom record.55.v8 record.55.v6 record.55.v10 tvar wff_pow wff_logbinop record.55.v7 record.55.v6 record.55.v9 tvar wff_pow
  wff_logbinop wff_quant wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop wff_quant wff_quant record.55.v2 record.55.v1 record.55.v4 record.55.v3 record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower wff_quant wff_quant
  wff_logbinop record.55.v2 record.55.v1 logbinopimplies logbinopimplies record.55.v11 record.55.v12 wff_logbinop record.55.v11 wff_logbinop record.55.v4 record.55.v3 record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower wff_quant record.55.v4 record.55.v3 logbinopand logbinopand
  record.55.v9 quant_ex record.55.v10 quant_ex logbinopand logbinopand record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than wff_atom record.55.v8 record.55.v6 record.55.v10 tvar wff_pow wff_logbinop record.55.v7
  record.55.v6 record.55.v9 tvar wff_pow wff_logbinop wff_quant wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop wff_quant record.55.v4 record.55.v3 logbinopimplies logbinopimplies record.55.v11 record.55.v12 wff_logbinop record.55.v11
  wff_logbinop record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower logbinopand logbinopand record.55.v9 quant_ex record.55.v10 quant_ex logbinopand logbinopand record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than
  wff_atom record.55.v8 record.55.v6 record.55.v10 tvar wff_pow wff_logbinop record.55.v7 record.55.v6 record.55.v9 tvar wff_pow wff_logbinop wff_quant wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop logbinopiff
  logbinopand logbinopand record.55.v9 quant_ex record.55.v10 quant_ex logbinopand logbinopand record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than wff_atom record.55.v8 record.55.v6 record.55.v10 tvar wff_pow
  wff_logbinop record.55.v7 record.55.v6 record.55.v9 tvar wff_pow wff_logbinop wff_quant wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower wff_logbinop logbinopimplies
  logbinopiff logbinopand logbinopand record.55.v9 quant_ex record.55.v10 quant_ex logbinopand logbinopand record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than wff_atom record.55.v8 record.55.v6 record.55.v10 tvar
  wff_pow wff_logbinop record.55.v7 record.55.v6 record.55.v9 tvar wff_pow wff_logbinop wff_quant wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower wff_logbinop
  logbinopimplies logbinopimplies record.55.v11 record.55.v12 wff_logbinop record.55.v11 wff_logbinop wff_logbinop record.55.v5 record.55.v6 record.55.v7 record.55.v8 record.55.v9 record.55.v10 df-nthrootlower logbinopiff logbinopand logbinopand record.55.v9 quant_ex record.55.v10 quant_ex
  logbinopand logbinopand record.55.v9 tvar record.55.v5 record.55.v10 tvar binop_times tbinop binpred_less_than wff_atom record.55.v8 record.55.v6 record.55.v10 tvar wff_pow wff_logbinop record.55.v7 record.55.v6 record.55.v9 tvar wff_pow
  wff_logbinop wff_quant wff_quant record.55.v8 wff_positive wff_logbinop record.55.v6 wff_positive wff_logbinop record.55.v5 record.55.v6 record.55.v7 record.55.v8 wff_nthrootlower wff_logbinop logbinopimplies logbinopimplies record.55.v11 record.55.v12 wff_logbinop record.55.v11 wff_logbinop
  ax-1 ax-mp alpha_1 alpha_1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.56.v0 $f wff v33v0 $.
record.56.v1 $f var v33v1 $.
record.56.v2 $f var v33v2 $.
record.56.v3 $f var v33v3 $.
record.56.v4 $f var v33v4 $.
record.56.v5 $f QUANT v33v5 $.
record.56.v6 $f var v33v6 $.
record.56.v7 $f term v33v7 $.
record.56.v8 $f term v33v8 $.
record.56.v9 $f term v33v9 $.
record.56.v10 $f term v33v10 $.
record.56.v11 $f term v33v11 $.
record.56.v12 $f term v33v12 $.
record.56.v13 $f wff v33v13 $.
record.56.v14 $f wff v33v14 $.
$d v33v6 v33v13 $.
$d v33v6 v33v14 $.
$d v33v4 v33v13 $.
$d v33v4 v33v14 $.
$d v33v3 v33v13 $.
$d v33v3 v33v14 $.
$d v33v2 v33v13 $.
$d v33v2 v33v14 $.
$d v33v1 v33v13 $.
$d v33v1 v33v14 $.
record.56 $p |- implies v33v0 forall v33v1 forall v33v2 forall v33v3 forall v33v4 iff v33v5 v33v6 ratbetween v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v5 v33v6 and ratle v33v9 v33v10 v33v7 v33v8 ratle v33v7 v33v8 v33v11 v33v12 $=
  record.56.v1 quant_all record.56.v2 quant_all record.56.v3 quant_all record.56.v4 quant_all logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle
  wff_logbinop wff_quant record.56.v6 record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant wff_quant wff_quant wff_quant logbinopimplies record.56.v1 quant_all record.56.v2 quant_all
  record.56.v3 quant_all record.56.v4 quant_all logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop wff_quant record.56.v6 record.56.v5
  record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant wff_quant wff_quant wff_quant record.56.v0 wff_logbinop logbinopimplies logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop
  record.56.v1 quant_all record.56.v2 quant_all record.56.v3 quant_all record.56.v4 quant_all logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle
  wff_logbinop wff_quant record.56.v6 record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant wff_quant wff_quant wff_quant record.56.v13 record.56.v14 ax-1 record.56.v1 logbinopimplies
  logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop record.56.v2 quant_all record.56.v3 quant_all record.56.v4 quant_all logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9
  record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop wff_quant record.56.v6 record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant wff_quant wff_quant record.56.v2 logbinopimplies
  logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop record.56.v3 quant_all record.56.v4 quant_all logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7
  record.56.v8 wff_ratle wff_logbinop wff_quant record.56.v6 record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant wff_quant record.56.v3 logbinopimplies logbinopimplies record.56.v13 record.56.v14
  wff_logbinop record.56.v13 wff_logbinop record.56.v4 quant_all logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop wff_quant record.56.v6
  record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant record.56.v4 logbinopimplies logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop logbinopiff record.56.v6 record.56.v5
  logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop wff_quant record.56.v6 record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween
  wff_quant wff_logbinop record.56.v6 record.56.v5 logbinopimplies logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween logbinopand record.56.v7 record.56.v8 record.56.v11
  record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop logbinopiff logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop record.56.v7
  record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_logbinop logbinopimplies logbinopiff logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop record.56.v7
  record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_logbinop logbinopimplies logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop wff_logbinop record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 df-ratbetween
  logbinopiff logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop record.56.v7 record.56.v8 record.56.v9 record.56.v10 record.56.v11 record.56.v12 wff_ratbetween wff_logbinop logbinopimplies
  logbinopimplies record.56.v13 record.56.v14 wff_logbinop record.56.v13 wff_logbinop ax-1 ax-mp alpha_1 alpha_2 alpha_2 alpha_2 alpha_2 ax-mp record.56.v1 quant_all record.56.v2 quant_all record.56.v3 quant_all record.56.v4 quant_all
  logbinopiff record.56.v6 record.56.v5 logbinopand record.56.v7 record.56.v8 record.56.v11 record.56.v12 wff_ratle record.56.v9 record.56.v10 record.56.v7 record.56.v8 wff_ratle wff_logbinop wff_quant record.56.v6 record.56.v5 record.56.v7 record.56.v8 record.56.v9 record.56.v10
  record.56.v11 record.56.v12 wff_ratbetween wff_quant wff_logbinop wff_quant wff_quant wff_quant wff_quant record.56.v0 ax-1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 $.
record.57.v0 $f wff v33v0 $.
record.57.v1 $f var v33v1 $.
record.57.v2 $f QUANT v33v2 $.
record.57.v3 $f var v33v3 $.
record.57.v4 $f QUANT v33v4 $.
record.57.v5 $f var v33v5 $.
record.57.v6 $f QUANT v33v6 $.
record.57.v7 $f var v33v7 $.
record.57.v8 $f QUANT v33v8 $.
record.57.v9 $f var v33v9 $.
record.57.v10 $f QUANT v33v10 $.
record.57.v11 $f var v33v11 $.
record.57.v12 $f QUANT v33v12 $.
record.57.v13 $f var v33v13 $.
record.57.v14 $f wff v33v14 $.
record.57.v15 $f wff v33v15 $.
record.57.v16 $f wff v33v16 $.
record.57.v17 $f wff v33v17 $.
$d v33v13 v33v16 $.
$d v33v13 v33v17 $.
$d v33v11 v33v16 $.
$d v33v11 v33v17 $.
$d v33v9 v33v16 $.
$d v33v9 v33v17 $.
$d v33v7 v33v16 $.
$d v33v7 v33v17 $.
$d v33v5 v33v16 $.
$d v33v5 v33v17 $.
$d v33v3 v33v16 $.
$d v33v3 v33v17 $.
$d v33v1 v33v16 $.
$d v33v1 v33v17 $.
record.57.h0 $e |- implies forall v33v1 iff v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v15 v33v0 $.
record.57.h1 $e |- iff v33v14 v33v15 $.
record.57 $p |- v33v0 $=
  record.57.v1 quant_all logbinopiff record.57.v3 record.57.v2 record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v15 wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant
  record.57.v3 record.57.v2 record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant record.57.v0
  logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop record.57.v1 quant_all logbinopiff record.57.v3 record.57.v2 record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12
  record.57.v15 wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.57.v3 record.57.v2 record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14 wff_quant wff_quant
  wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant record.57.v16 record.57.v17 ax-1 record.57.v1 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop logbinopiff record.57.v3 record.57.v2 record.57.v5 record.57.v4
  record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v15 wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.57.v3 record.57.v2 record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9
  record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop record.57.v3 record.57.v2 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop
  record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14 wff_quant wff_quant wff_quant wff_quant wff_quant record.57.v5 record.57.v4 record.57.v7 record.57.v6 record.57.v9 record.57.v8
  record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v15 wff_quant wff_quant wff_quant wff_quant wff_quant record.57.v5 record.57.v4 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop record.57.v7 record.57.v6 record.57.v9
  record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14 wff_quant wff_quant wff_quant wff_quant record.57.v7 record.57.v6 record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v15 wff_quant wff_quant wff_quant
  wff_quant record.57.v7 record.57.v6 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop record.57.v9 record.57.v8 record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14 wff_quant wff_quant wff_quant record.57.v9 record.57.v8
  record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v15 wff_quant wff_quant wff_quant record.57.v9 record.57.v8 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v14
  wff_quant wff_quant record.57.v11 record.57.v10 record.57.v13 record.57.v12 record.57.v15 wff_quant wff_quant record.57.v11 record.57.v10 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop record.57.v13 record.57.v12 record.57.v14 wff_quant
  record.57.v13 record.57.v12 record.57.v15 wff_quant record.57.v13 record.57.v12 logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop record.57.v14 record.57.v15 logbinopiff record.57.v15 record.57.v14 wff_logbinop logbinopimplies logbinopiff record.57.v15
  record.57.v14 wff_logbinop logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop wff_logbinop record.57.h1 logbinopiff record.57.v15 record.57.v14 wff_logbinop logbinopimplies logbinopimplies record.57.v16 record.57.v17 wff_logbinop record.57.v16 wff_logbinop
  ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 alpha_1 alpha_1 alpha_2 ax-mp record.57.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 $.
record.58.v0 $f wff v33v0 $.
record.58.v1 $f wff v33v1 $.
record.58.v2 $f var v33v2 $.
record.58.v3 $f var v33v3 $.
record.58.v4 $f QUANT v33v4 $.
record.58.v5 $f var v33v5 $.
record.58.v6 $f QUANT v33v6 $.
record.58.v7 $f var v33v7 $.
record.58.v8 $f QUANT v33v8 $.
record.58.v9 $f var v33v9 $.
record.58.v10 $f QUANT v33v10 $.
record.58.v11 $f var v33v11 $.
record.58.v12 $f QUANT v33v12 $.
record.58.v13 $f var v33v13 $.
record.58.v14 $f wff v33v14 $.
record.58.v15 $f wff v33v15 $.
record.58.v16 $f wff v33v16 $.
record.58.v17 $f wff v33v17 $.
$d v33v13 v33v16 $.
$d v33v13 v33v17 $.
$d v33v11 v33v16 $.
$d v33v11 v33v17 $.
$d v33v9 v33v16 $.
$d v33v9 v33v17 $.
$d v33v7 v33v16 $.
$d v33v7 v33v17 $.
$d v33v5 v33v16 $.
$d v33v5 v33v17 $.
$d v33v3 v33v16 $.
$d v33v3 v33v17 $.
$d v33v2 v33v16 $.
$d v33v2 v33v17 $.
record.58.h0 $e |- v33v1 $.
record.58.h1 $e |- implies v33v1 iff v33v0 forall v33v2 forall v33v3 iff v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v15 $.
record.58.h2 $e |- iff v33v14 v33v15 $.
record.58 $p |- v33v0 $=
  record.58.v2 quant_all record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant wff_quant wff_quant record.58.v5
  record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant wff_quant record.58.v0 logbinopimplies logbinopimplies record.58.v16
  record.58.v17 wff_logbinop record.58.v16 wff_logbinop record.58.v2 quant_all record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant
  wff_quant wff_quant wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant wff_quant
  record.58.v16 record.58.v17 ax-1 record.58.v2 logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10
  record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant wff_quant wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant
  wff_quant wff_quant wff_logbinop wff_quant record.58.v3 logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13
  record.58.v12 record.58.v15 wff_quant wff_quant wff_quant wff_quant wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant
  wff_quant wff_logbinop record.58.v5 record.58.v4 logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant
  wff_quant wff_quant record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant wff_quant record.58.v7 record.58.v6 logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop
  record.58.v16 wff_logbinop record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant
  record.58.v9 record.58.v8 logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant
  wff_quant record.58.v11 record.58.v10 logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop record.58.v13 record.58.v12 record.58.v14 wff_quant record.58.v13 record.58.v12 record.58.v15 wff_quant record.58.v13 record.58.v12 logbinopimplies logbinopimplies
  record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop record.58.v14 record.58.v15 logbinopiff record.58.v15 record.58.v14 wff_logbinop logbinopimplies logbinopiff record.58.v15 record.58.v14 wff_logbinop logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16
  wff_logbinop wff_logbinop record.58.h2 logbinopiff record.58.v15 record.58.v14 wff_logbinop logbinopimplies logbinopimplies record.58.v16 record.58.v17 wff_logbinop record.58.v16 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 alpha_1 alpha_2
  alpha_2 ax-mp logbinopiff record.58.v2 quant_all record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant
  wff_quant wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant wff_quant record.58.v0
  wff_logbinop logbinopimplies record.58.v0 record.58.v2 quant_all record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant
  wff_quant wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant wff_quant wff_logbinop
  record.58.v1 logbinopiff record.58.v2 quant_all record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant wff_quant wff_quant
  wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant wff_quant record.58.v0 wff_logbinop
  record.58.h0 record.58.h1 ax-mp record.58.v0 record.58.v2 quant_all record.58.v3 quant_all logbinopiff record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v15 wff_quant wff_quant
  wff_quant wff_quant wff_quant record.58.v5 record.58.v4 record.58.v7 record.58.v6 record.58.v9 record.58.v8 record.58.v11 record.58.v10 record.58.v13 record.58.v12 record.58.v14 wff_quant wff_quant wff_quant wff_quant wff_quant wff_logbinop wff_quant wff_quant
  bi2 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.59.v0 $f term v33v0 $.
record.59.v1 $f term v33v1 $.
record.59.v2 $f wff v33v2 $.
record.59.v3 $f wff v33v3 $.
record.59.h0 $e |- implies implies v33v2 v33v3 = v33v1 v33v0 $.
record.59.h1 $e |- iff v33v3 v33v2 $.
record.59 $p |- = v33v0 v33v1 $=
  record.59.v1 record.59.v0 binpred_equals wff_atom record.59.v0 record.59.v1 binpred_equals wff_atom logbinopimplies record.59.v3 record.59.v2 wff_logbinop record.59.v1 record.59.v0 binpred_equals wff_atom logbinopiff record.59.v2 record.59.v3 wff_logbinop logbinopimplies record.59.v3
  record.59.v2 wff_logbinop record.59.h1 record.59.v3 record.59.v2 bi2 ax-mp record.59.h0 ax-mp record.59.v1 record.59.v0 eq-sym ax-mp
$.
$}
