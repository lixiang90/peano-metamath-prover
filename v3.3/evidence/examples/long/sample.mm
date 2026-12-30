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
$v v33v0 v33v1 v33v2 v33v3 $.
record.0.v0 $f var v33v0 $.
record.0.v1 $f term v33v1 $.
record.0.v2 $f term v33v2 $.
record.0.v3 $f wff v33v3 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.0.h0 $e |- forall v33v0 v33v3 $.
record.0 $p |- forall v33v0 implies = v33v0 v33v1 implies = v33v0 v33v2 v33v3 $=
  record.0.v0 quant_all logbinopimplies record.0.v3 record.0.v0 tvar record.0.v2 binpred_equals wff_atom wff_logbinop wff_quant record.0.v0 quant_all logbinopimplies logbinopimplies record.0.v3 record.0.v0 tvar record.0.v2 binpred_equals wff_atom wff_logbinop
  record.0.v0 tvar record.0.v1 binpred_equals wff_atom wff_logbinop wff_quant record.0.v0 quant_all record.0.v3 wff_quant record.0.v0 quant_all logbinopimplies record.0.v3 record.0.v0 tvar record.0.v2 binpred_equals wff_atom wff_logbinop wff_quant
  record.0.h0 record.0.v2 record.0.v0 record.0.v3 all_elim ax-mp record.0.v1 record.0.v0 logbinopimplies record.0.v3 record.0.v0 tvar record.0.v2 binpred_equals wff_atom wff_logbinop all_elim ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.1.v0 $f var v33v0 $.
record.1.v1 $f term v33v1 $.
record.1.v2 $f QUANT v33v2 $.
record.1.v3 $f var v33v3 $.
record.1.v4 $f wff v33v4 $.
record.1.v5 $f wff v33v5 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
record.1.h0 $e |- iff iff v33v4 v33v5 = v33v0 v33v1 $.
record.1 $p |- implies = v33v0 v33v1 iff v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 $=
  record.1.v1 record.1.v0 record.1.v3 record.1.v2 record.1.v4 record.1.v5 logbinopiff record.1.v0 tvar record.1.v1 binpred_equals wff_atom logbinopiff record.1.v5 record.1.v4 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.1.v5 record.1.v4 wff_logbinop
  record.1.v0 tvar record.1.v1 binpred_equals wff_atom wff_logbinop record.1.h0 logbinopiff record.1.v5 record.1.v4 wff_logbinop record.1.v0 tvar record.1.v1 binpred_equals wff_atom bi2 ax-mp all_elim2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 $.
record.2.v0 $f var v33v0 $.
record.2.v1 $f term v33v1 $.
record.2.v2 $f QUANT v33v2 $.
record.2.v3 $f var v33v3 $.
record.2.v4 $f QUANT v33v4 $.
record.2.v5 $f var v33v5 $.
record.2.v6 $f wff v33v6 $.
record.2.v7 $f wff v33v7 $.
record.2.v8 $f var v33v8 $.
record.2.v9 $f term v33v9 $.
record.2.v10 $f term v33v10 $.
record.2.v11 $f term v33v11 $.
record.2.v12 $f term v33v12 $.
record.2.v13 $f term v33v13 $.
record.2.v14 $f term v33v14 $.
record.2.v15 $f term v33v15 $.
record.2.v16 $f term v33v16 $.
record.2.v17 $f wff v33v17 $.
$d v33v16 v33v8 $.
$d v33v15 v33v8 $.
$d v33v14 v33v8 $.
$d v33v13 v33v8 $.
$d v33v12 v33v8 $.
$d v33v11 v33v8 $.
$d v33v10 v33v8 $.
$d v33v9 v33v8 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
record.2.h0 $e |- implies forall v33v8 implies = v33v8 v33v9 implies = v33v8 v33v10 implies = v33v8 v33v11 implies = v33v8 v33v12 implies = v33v8 v33v13 implies = v33v8 v33v14 implies = v33v8 v33v15 implies = v33v8 v33v16 v33v17 iff iff v33v6 v33v7 = v33v0 v33v1 $.
record.2.h1 $e |- forall v33v8 v33v17 $.
record.2 $p |- implies = v33v0 v33v1 iff v33v2 v33v3 v33v4 v33v5 v33v6 v33v2 v33v3 v33v4 v33v5 v33v7 $=
  record.2.v3 record.2.v2 record.2.v0 tvar record.2.v1 binpred_equals wff_atom record.2.v5 record.2.v4 record.2.v6 wff_quant record.2.v5 record.2.v4 record.2.v7 wff_quant record.2.v0 record.2.v1 record.2.v4 record.2.v5 record.2.v6 record.2.v7 record.2.v8
  quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.2.v17 record.2.v8 tvar record.2.v16 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v15 binpred_equals wff_atom wff_logbinop
  record.2.v8 tvar record.2.v14 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v13 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v12 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v11 binpred_equals
  wff_atom wff_logbinop record.2.v8 tvar record.2.v10 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v9 binpred_equals wff_atom wff_logbinop wff_quant logbinopiff record.2.v0 tvar record.2.v1 binpred_equals wff_atom logbinopiff
  record.2.v7 record.2.v6 wff_logbinop wff_logbinop record.2.v8 record.2.v9 record.2.v10 logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.2.v17 record.2.v8 tvar record.2.v16 binpred_equals wff_atom wff_logbinop record.2.v8 tvar
  record.2.v15 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v14 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v13 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v12 binpred_equals wff_atom wff_logbinop
  record.2.v8 tvar record.2.v11 binpred_equals wff_atom wff_logbinop record.2.v8 record.2.v11 record.2.v12 logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.2.v17 record.2.v8 tvar record.2.v16 binpred_equals wff_atom wff_logbinop record.2.v8 tvar
  record.2.v15 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v14 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v13 binpred_equals wff_atom wff_logbinop record.2.v8 record.2.v13 record.2.v14 logbinopimplies logbinopimplies record.2.v17
  record.2.v8 tvar record.2.v16 binpred_equals wff_atom wff_logbinop record.2.v8 tvar record.2.v15 binpred_equals wff_atom wff_logbinop record.2.v8 record.2.v15 record.2.v16 record.2.v17 record.2.h1 record.0 record.0 record.0 record.0 record.2.h0
  ax-mp record.1 alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 $.
record.3.v0 $f var v33v0 $.
record.3.v1 $f term v33v1 $.
record.3.v2 $f QUANT v33v2 $.
record.3.v3 $f var v33v3 $.
record.3.v4 $f QUANT v33v4 $.
record.3.v5 $f var v33v5 $.
record.3.v6 $f wff v33v6 $.
record.3.v7 $f wff v33v7 $.
record.3.v8 $f var v33v8 $.
record.3.v9 $f term v33v9 $.
record.3.v10 $f term v33v10 $.
record.3.v11 $f term v33v11 $.
record.3.v12 $f term v33v12 $.
record.3.v13 $f term v33v13 $.
record.3.v14 $f term v33v14 $.
record.3.v15 $f term v33v15 $.
record.3.v16 $f term v33v16 $.
record.3.v17 $f wff v33v17 $.
$d v33v16 v33v8 $.
$d v33v15 v33v8 $.
$d v33v14 v33v8 $.
$d v33v13 v33v8 $.
$d v33v12 v33v8 $.
$d v33v11 v33v8 $.
$d v33v10 v33v8 $.
$d v33v9 v33v8 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
record.3.h0 $e |- implies forall v33v8 implies = v33v8 v33v9 implies = v33v8 v33v10 implies = v33v8 v33v11 implies = v33v8 v33v12 implies = v33v8 v33v13 implies = v33v8 v33v14 implies = v33v8 v33v15 implies = v33v8 v33v16 v33v17 iff iff v33v6 v33v7 = v33v0 v33v1 $.
record.3.h1 $e |- forall v33v8 v33v17 $.
record.3 $p |- implies = v33v0 v33v1 iff v33v2 v33v3 v33v4 v33v5 v33v6 v33v2 v33v3 v33v4 v33v5 v33v7 $=
  record.3.v3 record.3.v2 record.3.v0 tvar record.3.v1 binpred_equals wff_atom record.3.v5 record.3.v4 record.3.v6 wff_quant record.3.v5 record.3.v4 record.3.v7 wff_quant record.3.v1 record.3.v0 record.3.v5 record.3.v4 record.3.v6 record.3.v7 logbinopiff
  record.3.v0 tvar record.3.v1 binpred_equals wff_atom logbinopiff record.3.v7 record.3.v6 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.3.v7 record.3.v6 wff_logbinop record.3.v0 tvar record.3.v1 binpred_equals wff_atom wff_logbinop record.3.v8
  quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals
  wff_atom wff_logbinop record.3.v8 tvar record.3.v10 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v9 binpred_equals wff_atom wff_logbinop wff_quant logbinopiff record.3.v0 tvar record.3.v1 binpred_equals wff_atom logbinopiff
  record.3.v7 record.3.v6 wff_logbinop wff_logbinop record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar
  record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v10 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies
  logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar
  record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v10 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v9 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals
  wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16
  binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8
  tvar record.3.v12 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v10 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies
  logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17
  record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals
  wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17
  record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals
  wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom
  wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all
  logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop
  wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar
  record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15
  binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8
  quant_all logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop wff_quant record.3.v8 quant_all record.3.v17 wff_quant record.3.v8
  quant_all logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop wff_quant record.3.h1 record.3.v16 record.3.v8 record.3.v17 all_elim ax-mp record.3.v15 record.3.v8 logbinopimplies record.3.v17 record.3.v8 tvar
  record.3.v16 binpred_equals wff_atom wff_logbinop all_elim ax-mp record.3.v14 record.3.v8 logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom
  wff_logbinop all_elim ax-mp record.3.v13 record.3.v8 logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8
  tvar record.3.v14 binpred_equals wff_atom wff_logbinop all_elim ax-mp record.3.v12 record.3.v8 logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar
  record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop all_elim ax-mp record.3.v11 record.3.v8 logbinopimplies logbinopimplies
  logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop
  record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop all_elim ax-mp record.3.v10 record.3.v8 logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies logbinopimplies
  record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v13
  binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop all_elim ax-mp record.3.v9 record.3.v8 logbinopimplies logbinopimplies logbinopimplies
  logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.3.v17 record.3.v8 tvar record.3.v16 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v15 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v14 binpred_equals wff_atom
  wff_logbinop record.3.v8 tvar record.3.v13 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v12 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v11 binpred_equals wff_atom wff_logbinop record.3.v8 tvar record.3.v10
  binpred_equals wff_atom wff_logbinop all_elim ax-mp record.3.h0 ax-mp logbinopiff record.3.v7 record.3.v6 wff_logbinop record.3.v0 tvar record.3.v1 binpred_equals wff_atom bi2 ax-mp all_elim2 alpha_1
$.
$}
