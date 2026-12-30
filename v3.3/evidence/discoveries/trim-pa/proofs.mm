$c * + 0 < BINOP BINPRED LOGBINOP QUANT S abundantnumber and arithsum arithterm beta between binomial composite congruent coprime cube deficientnumber divides divisorcount divisorsum eulerphi even exists factorial fermatnumber fibonacci forall gcdrel ge geomseries geomterm gt iff implies intabs intadd inteq intle intlt intmul intneg lcmrel le licertlower licertlowerstep licertupper licertupperstep lilower liupper lnlower lnqlower lnqupper lnupper logsum logsumstep logtail logterm maxrel mersenne minrel multiplicativeorder natdiff natminusrootle natne not nthrootexact nthrootlower nthrootupper or pellsolution perfectnumber perfectpower pntat positive pow prime primecount properdivides pythagorean qabs qadd qeq qle qlt qmul qneg quadraticresidue qvalid ratabsle ratabslt ratadd ratbetween ratle ratlt ratminusnatrootle ratsub remainder rhat seqat seqprod seqsum sqrtinterval sqrtlower sqrtupper square squarefree sumfoursquares sumtwosquares term valuation var wff |- $.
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
${ binpred_less_than $a BINPRED < $. $}
${ quant_all $a QUANT forall $. $}
${ quant_ex $a QUANT exists $. $}
${ $v s t binpred $. v33h13.0 $f term s $. v33h13.1 $f term t $. v33h13.2 $f BINPRED binpred $. wff_atom $a wff binpred s t $. $}
${ $v psi $. v33h14.0 $f wff psi $. wff_not $a wff not psi $. $}
${ $v logbinop phi psi $. v33h15.0 $f LOGBINOP logbinop $. v33h15.1 $f wff phi $. v33h15.2 $f wff psi $. wff_logbinop $a wff logbinop psi phi $. $}
${ $v v quant phi $. v33h16.0 $f var v $. v33h16.1 $f QUANT quant $. v33h16.2 $f wff phi $. wff_quant $a wff quant v phi $. $}
${ $v phi psi $. v33h17.0 $f wff phi $. v33h17.1 $f wff psi $. ax-1 $a |- implies phi implies psi phi $. $}
${ $v phi psi chi $. v33h18.0 $f wff phi $. v33h18.1 $f wff psi $. v33h18.2 $f wff chi $. ax-2 $a |- implies implies phi implies psi chi implies implies phi psi implies phi chi $. $}
${ $v phi psi $. v33h19.0 $f wff phi $. v33h19.1 $f wff psi $. ax-3 $a |- implies implies not phi not psi implies psi phi $. $}
${ $v phi psi $. v33h20.0 $f wff phi $. v33h20.1 $f wff psi $. v33h20.2 $e |- phi $. v33h20.3 $e |- implies phi psi $. ax-mp $a |- psi $. $}
${ $v phi psi $. v33h21.0 $f wff phi $. v33h21.1 $f wff psi $. bi1 $a |- implies iff phi psi implies phi psi $. $}
${ $v phi psi $. v33h22.0 $f wff phi $. v33h22.1 $f wff psi $. bi2 $a |- implies iff phi psi implies psi phi $. $}
${ $v phi psi $. v33h23.0 $f wff phi $. v33h23.1 $f wff psi $. bi3 $a |- implies implies phi psi implies implies psi phi iff phi psi $. $}
${ $v phi psi $. v33h24.0 $f wff phi $. v33h24.1 $f wff psi $. df-an $a |- iff and phi psi not implies phi not psi $. $}
${ $v phi psi $. v33h25.0 $f wff phi $. v33h25.1 $f wff psi $. df-or $a |- iff or phi psi implies not phi psi $. $}
${ $v x quant phi psi chi $. v33h26.0 $f var x $. v33h26.1 $f QUANT quant $. v33h26.2 $f wff phi $. v33h26.3 $f wff psi $. v33h26.4 $f wff chi $. v33h26.5 $e |- implies phi iff psi chi $. $d phi x $. alpha_1 $a |- implies phi iff quant x psi quant x chi $. $}
${ $v x phi chi $. v33h27.0 $f var x $. v33h27.1 $f wff phi $. v33h27.2 $f wff chi $. v33h27.3 $e |- implies phi chi $. $d phi x $. alpha_2 $a |- implies phi forall x chi $. $}
${ $v x phi $. v33h28.0 $f var x $. v33h28.1 $f wff phi $. exists_def $a |- iff exists x phi not forall x not phi $. $}
${ $v a b $. v33h29.0 $f term a $. v33h29.1 $f term b $. wff_le $a wff le a b $. $}
${ $v a b $. v33h30.0 $f term a $. v33h30.1 $f term b $. wff_divides $a wff divides a b $. $}
${ $v a $. v33h31.0 $f term a $. wff_prime $a wff prime a $. $}
${ $v a $. v33h32.0 $f term a $. wff_even $a wff even a $. $}
${ $v a b c d $. v33h33.0 $f term a $. v33h33.1 $f term b $. v33h33.2 $f term c $. v33h33.3 $f term d $. wff_beta $a wff beta a b c d $. $}
${ $v a b c $. v33h34.0 $f term a $. v33h34.1 $f term b $. v33h34.2 $f term c $. wff_pow $a wff pow a b c $. $}
${ $v a b $. v33h35.0 $f term a $. v33h35.1 $f term b $. wff_primecount $a wff primecount a b $. $}
${ $v a b c d $. v33h36.0 $f term a $. v33h36.1 $f term b $. v33h36.2 $f term c $. v33h36.3 $f term d $. wff_ratle $a wff ratle a b c d $. $}
${ $v a b c d $. v33h37.0 $f term a $. v33h37.1 $f term b $. v33h37.2 $f term c $. v33h37.3 $f term d $. wff_ratlt $a wff ratlt a b c d $. $}
${ $v a b c d e f $. v33h38.0 $f term a $. v33h38.1 $f term b $. v33h38.2 $f term c $. v33h38.3 $f term d $. v33h38.4 $f term e $. v33h38.5 $f term f $. wff_ratadd $a wff ratadd a b c d e f $. $}
${ $v a b c d e f $. v33h39.0 $f term a $. v33h39.1 $f term b $. v33h39.2 $f term c $. v33h39.3 $f term d $. v33h39.4 $f term e $. v33h39.5 $f term f $. wff_ratsub $a wff ratsub a b c d e f $. $}
${ $v a b c d $. v33h40.0 $f term a $. v33h40.1 $f term b $. v33h40.2 $f term c $. v33h40.3 $f term d $. wff_logterm $a wff logterm a b c d $. $}
${ $v a b c d e f $. v33h41.0 $f term a $. v33h41.1 $f term b $. v33h41.2 $f term c $. v33h41.3 $f term d $. v33h41.4 $f term e $. v33h41.5 $f term f $. wff_logsumstep $a wff logsumstep a b c d e f $. $}
${ $v a b c d $. v33h42.0 $f term a $. v33h42.1 $f term b $. v33h42.2 $f term c $. v33h42.3 $f term d $. wff_logsum $a wff logsum a b c d $. $}
${ $v a b c d $. v33h43.0 $f term a $. v33h43.1 $f term b $. v33h43.2 $f term c $. v33h43.3 $f term d $. wff_logtail $a wff logtail a b c d $. $}
${ $v a b c $. v33h44.0 $f term a $. v33h44.1 $f term b $. v33h44.2 $f term c $. wff_lnlower $a wff lnlower a b c $. $}
${ $v a b c $. v33h45.0 $f term a $. v33h45.1 $f term b $. v33h45.2 $f term c $. wff_lnupper $a wff lnupper a b c $. $}
${ $v a b c d $. v33h46.0 $f term a $. v33h46.1 $f term b $. v33h46.2 $f term c $. v33h46.3 $f term d $. wff_lnqlower $a wff lnqlower a b c d $. $}
${ $v a b c d $. v33h47.0 $f term a $. v33h47.1 $f term b $. v33h47.2 $f term c $. v33h47.3 $f term d $. wff_lnqupper $a wff lnqupper a b c d $. $}
${ $v a b c d e f $. v33h48.0 $f term a $. v33h48.1 $f term b $. v33h48.2 $f term c $. v33h48.3 $f term d $. v33h48.4 $f term e $. v33h48.5 $f term f $. wff_licertlowerstep $a wff licertlowerstep a b c d e f $. $}
${ $v a b c d e f $. v33h49.0 $f term a $. v33h49.1 $f term b $. v33h49.2 $f term c $. v33h49.3 $f term d $. v33h49.4 $f term e $. v33h49.5 $f term f $. wff_licertupperstep $a wff licertupperstep a b c d e f $. $}
${ $v a b c d $. v33h50.0 $f term a $. v33h50.1 $f term b $. v33h50.2 $f term c $. v33h50.3 $f term d $. wff_licertlower $a wff licertlower a b c d $. $}
${ $v a b c d $. v33h51.0 $f term a $. v33h51.1 $f term b $. v33h51.2 $f term c $. v33h51.3 $f term d $. wff_licertupper $a wff licertupper a b c d $. $}
${ $v a b c $. v33h52.0 $f term a $. v33h52.1 $f term b $. v33h52.2 $f term c $. wff_lilower $a wff lilower a b c $. $}
${ $v a b c $. v33h53.0 $f term a $. v33h53.1 $f term b $. v33h53.2 $f term c $. wff_liupper $a wff liupper a b c $. $}
${ $v a b c $. v33h54.0 $f term a $. v33h54.1 $f term b $. v33h54.2 $f term c $. wff_pntat $a wff pntat a b c $. $}
${ $v a b c d e f g $. v33h55.0 $f term a $. v33h55.1 $f term b $. v33h55.2 $f term c $. v33h55.3 $f term d $. v33h55.4 $f term e $. v33h55.5 $f term f $. v33h55.6 $f term g $. wff_natminusrootle $a wff natminusrootle a b c d e f g $. $}
${ $v a b c d e f g $. v33h56.0 $f term a $. v33h56.1 $f term b $. v33h56.2 $f term c $. v33h56.3 $f term d $. v33h56.4 $f term e $. v33h56.5 $f term f $. v33h56.6 $f term g $. wff_ratminusnatrootle $a wff ratminusnatrootle a b c d e f g $. $}
${ $v a b $. v33h57.0 $f term a $. v33h57.1 $f term b $. wff_rhat $a wff rhat a b $. $}
${ $v a b c d $. v33h58.0 $f term a $. v33h58.1 $f term b $. v33h58.2 $f term c $. v33h58.3 $f term d $. df-ratle $a |- iff ratle a b c d and < 0 b and < 0 d le * a d * c b $. $}
${ $v a b c d $. v33h59.0 $f term a $. v33h59.1 $f term b $. v33h59.2 $f term c $. v33h59.3 $f term d $. df-ratlt $a |- iff ratlt a b c d and < 0 b and < 0 d < * a d * c b $. $}
${ $v a b c d e f $. v33h60.0 $f term a $. v33h60.1 $f term b $. v33h60.2 $f term c $. v33h60.3 $f term d $. v33h60.4 $f term e $. v33h60.5 $f term f $. df-ratsub $a |- iff ratsub a b c d e f ratadd c d e f a b $. $}
${ $v a b c d e f x0 x1 x2 x3 x4 x5 $. v33h61.0 $f term a $. v33h61.1 $f term b $. v33h61.2 $f term c $. v33h61.3 $f term d $. v33h61.4 $f term e $. v33h61.5 $f term f $. v33h61.6 $f var x0 $. v33h61.7 $f var x1 $. v33h61.8 $f var x2 $. v33h61.9 $f var x3 $. v33h61.10 $f var x4 $. v33h61.11 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d e x0 $. $d e x1 $. $d e x2 $. $d e x3 $. $d e x4 $. $d e x5 $. $d f x0 $. $d f x1 $. $d f x2 $. $d f x3 $. $d f x4 $. $d f x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-logsumstep $a |- iff logsumstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and logterm a f x4 x5 ratadd x0 x1 x4 x5 x2 x3 $. $}
${ $v a b c d x0 x1 x2 x3 x4 $. v33h62.0 $f term a $. v33h62.1 $f term b $. v33h62.2 $f term c $. v33h62.3 $f term d $. v33h62.4 $f var x0 $. v33h62.5 $f var x1 $. v33h62.6 $f var x2 $. v33h62.7 $f var x3 $. v33h62.8 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-logsum $a |- iff logsum a b c d exists x1 exists x2 exists x3 exists x4 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 b c and beta x3 x4 b d forall x0 implies < x0 b logsumstep a x1 x2 x3 x4 x0 $. $}
${ $v a b c x0 x1 x2 $. v33h63.0 $f term a $. v33h63.1 $f term b $. v33h63.2 $f term c $. v33h63.3 $f var x0 $. v33h63.4 $f var x1 $. v33h63.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-lnlower $a |- iff lnlower a b c exists x0 exists x1 exists x2 and logsum a x0 x1 x2 ratlt b c x1 x2 $. $}
${ $v a b c x0 x1 x2 x3 x4 x5 x6 $. v33h64.0 $f term a $. v33h64.1 $f term b $. v33h64.2 $f term c $. v33h64.3 $f var x0 $. v33h64.4 $f var x1 $. v33h64.5 $f var x2 $. v33h64.6 $f var x3 $. v33h64.7 $f var x4 $. v33h64.8 $f var x5 $. v33h64.9 $f var x6 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d a x6 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d b x6 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d c x6 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x0 x6 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x1 x6 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x2 x6 $. $d x3 x4 $. $d x3 x5 $. $d x3 x6 $. $d x4 x5 $. $d x4 x6 $. $d x5 x6 $. df-lnupper $a |- iff lnupper a b c exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 exists x6 and logsum a x0 x1 x2 and logtail a x0 x3 x4 and ratadd x1 x2 x3 x4 x5 x6 ratlt x5 x6 b c $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h65.0 $f term a $. v33h65.1 $f term b $. v33h65.2 $f term c $. v33h65.3 $f term d $. v33h65.4 $f var x0 $. v33h65.5 $f var x1 $. v33h65.6 $f var x2 $. v33h65.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-lnqlower $a |- iff lnqlower a b c d exists x0 exists x1 exists x2 exists x3 and lnlower a x0 x1 and lnupper b x2 x3 ratsub x0 x1 x2 x3 c d $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h66.0 $f term a $. v33h66.1 $f term b $. v33h66.2 $f term c $. v33h66.3 $f term d $. v33h66.4 $f var x0 $. v33h66.5 $f var x1 $. v33h66.6 $f var x2 $. v33h66.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-lnqupper $a |- iff lnqupper a b c d exists x0 exists x1 exists x2 exists x3 and lnupper a x0 x1 and lnlower b x2 x3 ratsub x0 x1 x2 x3 c d $. $}
${ $v a b c d e f x0 x1 x2 x3 x4 x5 $. v33h67.0 $f term a $. v33h67.1 $f term b $. v33h67.2 $f term c $. v33h67.3 $f term d $. v33h67.4 $f term e $. v33h67.5 $f term f $. v33h67.6 $f var x0 $. v33h67.7 $f var x1 $. v33h67.8 $f var x2 $. v33h67.9 $f var x3 $. v33h67.10 $f var x4 $. v33h67.11 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d e x0 $. $d e x1 $. $d e x2 $. $d e x3 $. $d e x4 $. $d e x5 $. $d f x0 $. $d f x1 $. $d f x2 $. $d f x3 $. $d f x4 $. $d f x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-licertlowerstep $a |- iff licertlowerstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and lnqupper + * S S 0 a S f a x4 x5 ratadd x0 x1 x5 * a x4 x2 x3 $. $}
${ $v a b c d e f x0 x1 x2 x3 x4 x5 $. v33h68.0 $f term a $. v33h68.1 $f term b $. v33h68.2 $f term c $. v33h68.3 $f term d $. v33h68.4 $f term e $. v33h68.5 $f term f $. v33h68.6 $f var x0 $. v33h68.7 $f var x1 $. v33h68.8 $f var x2 $. v33h68.9 $f var x3 $. v33h68.10 $f var x4 $. v33h68.11 $f var x5 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d c x5 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d d x4 $. $d d x5 $. $d e x0 $. $d e x1 $. $d e x2 $. $d e x3 $. $d e x4 $. $d e x5 $. $d f x0 $. $d f x1 $. $d f x2 $. $d f x3 $. $d f x4 $. $d f x5 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x3 x4 $. $d x3 x5 $. $d x4 x5 $. df-licertupperstep $a |- iff licertupperstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and lnqlower + * S S 0 a f a x4 x5 ratadd x0 x1 x5 * a x4 x2 x3 $. $}
${ $v a b c x0 x1 x2 $. v33h69.0 $f term a $. v33h69.1 $f term b $. v33h69.2 $f term c $. v33h69.3 $f var x0 $. v33h69.4 $f var x1 $. v33h69.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-lilower $a |- iff lilower a b c exists x0 exists x1 exists x2 and licertlower a x0 x1 x2 ratlt b c x1 x2 $. $}
${ $v a b c x0 x1 x2 $. v33h70.0 $f term a $. v33h70.1 $f term b $. v33h70.2 $f term c $. v33h70.3 $f var x0 $. v33h70.4 $f var x1 $. v33h70.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-liupper $a |- iff liupper a b c exists x0 exists x1 exists x2 and licertupper a x0 x1 x2 ratlt x1 x2 b c $. $}
${ $v a b c x0 x1 x2 x3 x4 $. v33h71.0 $f term a $. v33h71.1 $f term b $. v33h71.2 $f term c $. v33h71.3 $f var x0 $. v33h71.4 $f var x1 $. v33h71.5 $f var x2 $. v33h71.6 $f var x3 $. v33h71.7 $f var x4 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d c x4 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x2 x3 $. $d x2 x4 $. $d x3 x4 $. df-pntat $a |- iff pntat a b c exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and < 0 c and primecount a x0 and lnlower a x1 x2 and lnupper a x3 x4 and < * c * x0 x3 * + c b * a x4 < * c * a x2 + * c * x0 x1 * b * a x2 $. $}
${ $v a b x0 x1 x2 x3 x4 x5 x6 $. v33h72.0 $f term a $. v33h72.1 $f term b $. v33h72.2 $f var x0 $. v33h72.3 $f var x1 $. v33h72.4 $f var x2 $. v33h72.5 $f var x3 $. v33h72.6 $f var x4 $. v33h72.7 $f var x5 $. v33h72.8 $f var x6 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d a x4 $. $d a x5 $. $d a x6 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d b x4 $. $d b x5 $. $d b x6 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x0 x4 $. $d x0 x5 $. $d x0 x6 $. $d x1 x2 $. $d x1 x3 $. $d x1 x4 $. $d x1 x5 $. $d x1 x6 $. $d x2 x3 $. $d x2 x4 $. $d x2 x5 $. $d x2 x6 $. $d x3 x4 $. $d x3 x5 $. $d x3 x6 $. $d x4 x5 $. $d x4 x6 $. $d x5 x6 $. df-rhat $a |- iff rhat a b exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 exists x6 and primecount a x0 and lilower a x1 x2 and liupper a x3 x4 and lnlower a x5 x6 and natminusrootle x0 x1 x2 b a x5 x6 ratminusnatrootle x0 x3 x4 b a x5 x6 $. $}
${ $v a b $. v33h73.0 $f term a $. v33h73.1 $f term b $. wff_natne $a wff natne a b $. $}
${ $v a $. v33h74.0 $f term a $. wff_positive $a wff positive a $. $}
${ $v a b $. v33h75.0 $f term a $. v33h75.1 $f term b $. wff_ge $a wff ge a b $. $}
${ $v a b $. v33h76.0 $f term a $. v33h76.1 $f term b $. wff_gt $a wff gt a b $. $}
${ $v a b c $. v33h77.0 $f term a $. v33h77.1 $f term b $. v33h77.2 $f term c $. wff_between $a wff between a b c $. $}
${ $v a b c $. v33h78.0 $f term a $. v33h78.1 $f term b $. v33h78.2 $f term c $. wff_natdiff $a wff natdiff a b c $. $}
${ $v a b c $. v33h79.0 $f term a $. v33h79.1 $f term b $. v33h79.2 $f term c $. wff_minrel $a wff minrel a b c $. $}
${ $v a b c $. v33h80.0 $f term a $. v33h80.1 $f term b $. v33h80.2 $f term c $. wff_maxrel $a wff maxrel a b c $. $}
${ $v a b $. v33h81.0 $f term a $. v33h81.1 $f term b $. wff_properdivides $a wff properdivides a b $. $}
${ $v a $. v33h82.0 $f term a $. wff_composite $a wff composite a $. $}
${ $v a b $. v33h83.0 $f term a $. v33h83.1 $f term b $. wff_coprime $a wff coprime a b $. $}
${ $v a b c $. v33h84.0 $f term a $. v33h84.1 $f term b $. v33h84.2 $f term c $. wff_gcdrel $a wff gcdrel a b c $. $}
${ $v a b c $. v33h85.0 $f term a $. v33h85.1 $f term b $. v33h85.2 $f term c $. wff_lcmrel $a wff lcmrel a b c $. $}
${ $v a b c $. v33h86.0 $f term a $. v33h86.1 $f term b $. v33h86.2 $f term c $. wff_congruent $a wff congruent a b c $. $}
${ $v a b c $. v33h87.0 $f term a $. v33h87.1 $f term b $. v33h87.2 $f term c $. wff_remainder $a wff remainder a b c $. $}
${ $v a $. v33h88.0 $f term a $. wff_square $a wff square a $. $}
${ $v a $. v33h89.0 $f term a $. wff_cube $a wff cube a $. $}
${ $v a $. v33h90.0 $f term a $. wff_sumtwosquares $a wff sumtwosquares a $. $}
${ $v a $. v33h91.0 $f term a $. wff_sumfoursquares $a wff sumfoursquares a $. $}
${ $v a b c $. v33h92.0 $f term a $. v33h92.1 $f term b $. v33h92.2 $f term c $. wff_pythagorean $a wff pythagorean a b c $. $}
${ $v a b c $. v33h93.0 $f term a $. v33h93.1 $f term b $. v33h93.2 $f term c $. wff_pellsolution $a wff pellsolution a b c $. $}
${ $v a b $. v33h94.0 $f term a $. v33h94.1 $f term b $. wff_quadraticresidue $a wff quadraticresidue a b $. $}
${ $v a $. v33h95.0 $f term a $. wff_squarefree $a wff squarefree a $. $}
${ $v a b c $. v33h96.0 $f term a $. v33h96.1 $f term b $. v33h96.2 $f term c $. wff_valuation $a wff valuation a b c $. $}
${ $v a $. v33h97.0 $f term a $. wff_perfectpower $a wff perfectpower a $. $}
${ $v a b c $. v33h98.0 $f term a $. v33h98.1 $f term b $. v33h98.2 $f term c $. wff_multiplicativeorder $a wff multiplicativeorder a b c $. $}
${ $v a b $. v33h99.0 $f term a $. v33h99.1 $f term b $. wff_mersenne $a wff mersenne a b $. $}
${ $v a b $. v33h100.0 $f term a $. v33h100.1 $f term b $. wff_fermatnumber $a wff fermatnumber a b $. $}
${ $v a b c d $. v33h101.0 $f term a $. v33h101.1 $f term b $. v33h101.2 $f term c $. v33h101.3 $f term d $. wff_seqat $a wff seqat a b c d $. $}
${ $v a b c d $. v33h102.0 $f term a $. v33h102.1 $f term b $. v33h102.2 $f term c $. v33h102.3 $f term d $. wff_seqsum $a wff seqsum a b c d $. $}
${ $v a b c d $. v33h103.0 $f term a $. v33h103.1 $f term b $. v33h103.2 $f term c $. v33h103.3 $f term d $. wff_seqprod $a wff seqprod a b c d $. $}
${ $v a b $. v33h104.0 $f term a $. v33h104.1 $f term b $. wff_factorial $a wff factorial a b $. $}
${ $v a b $. v33h105.0 $f term a $. v33h105.1 $f term b $. wff_fibonacci $a wff fibonacci a b $. $}
${ $v a b c $. v33h106.0 $f term a $. v33h106.1 $f term b $. v33h106.2 $f term c $. wff_binomial $a wff binomial a b c $. $}
${ $v a b c d $. v33h107.0 $f term a $. v33h107.1 $f term b $. v33h107.2 $f term c $. v33h107.3 $f term d $. wff_arithterm $a wff arithterm a b c d $. $}
${ $v a b c d $. v33h108.0 $f term a $. v33h108.1 $f term b $. v33h108.2 $f term c $. v33h108.3 $f term d $. wff_geomterm $a wff geomterm a b c d $. $}
${ $v a b c d $. v33h109.0 $f term a $. v33h109.1 $f term b $. v33h109.2 $f term c $. v33h109.3 $f term d $. wff_arithsum $a wff arithsum a b c d $. $}
${ $v a b c d $. v33h110.0 $f term a $. v33h110.1 $f term b $. v33h110.2 $f term c $. v33h110.3 $f term d $. wff_geomseries $a wff geomseries a b c d $. $}
${ $v a b $. v33h111.0 $f term a $. v33h111.1 $f term b $. wff_divisorcount $a wff divisorcount a b $. $}
${ $v a b $. v33h112.0 $f term a $. v33h112.1 $f term b $. wff_divisorsum $a wff divisorsum a b $. $}
${ $v a b $. v33h113.0 $f term a $. v33h113.1 $f term b $. wff_eulerphi $a wff eulerphi a b $. $}
${ $v a $. v33h114.0 $f term a $. wff_perfectnumber $a wff perfectnumber a $. $}
${ $v a $. v33h115.0 $f term a $. wff_abundantnumber $a wff abundantnumber a $. $}
${ $v a $. v33h116.0 $f term a $. wff_deficientnumber $a wff deficientnumber a $. $}
${ $v a b c d $. v33h117.0 $f term a $. v33h117.1 $f term b $. v33h117.2 $f term c $. v33h117.3 $f term d $. wff_inteq $a wff inteq a b c d $. $}
${ $v a b c d $. v33h118.0 $f term a $. v33h118.1 $f term b $. v33h118.2 $f term c $. v33h118.3 $f term d $. wff_intle $a wff intle a b c d $. $}
${ $v a b c d $. v33h119.0 $f term a $. v33h119.1 $f term b $. v33h119.2 $f term c $. v33h119.3 $f term d $. wff_intlt $a wff intlt a b c d $. $}
${ $v a b c d e f $. v33h120.0 $f term a $. v33h120.1 $f term b $. v33h120.2 $f term c $. v33h120.3 $f term d $. v33h120.4 $f term e $. v33h120.5 $f term f $. wff_intadd $a wff intadd a b c d e f $. $}
${ $v a b c d e f $. v33h121.0 $f term a $. v33h121.1 $f term b $. v33h121.2 $f term c $. v33h121.3 $f term d $. v33h121.4 $f term e $. v33h121.5 $f term f $. wff_intmul $a wff intmul a b c d e f $. $}
${ $v a b c d $. v33h122.0 $f term a $. v33h122.1 $f term b $. v33h122.2 $f term c $. v33h122.3 $f term d $. wff_intneg $a wff intneg a b c d $. $}
${ $v a b c $. v33h123.0 $f term a $. v33h123.1 $f term b $. v33h123.2 $f term c $. wff_intabs $a wff intabs a b c $. $}
${ $v a b c $. v33h124.0 $f term a $. v33h124.1 $f term b $. v33h124.2 $f term c $. wff_qvalid $a wff qvalid a b c $. $}
${ $v a b c d e f $. v33h125.0 $f term a $. v33h125.1 $f term b $. v33h125.2 $f term c $. v33h125.3 $f term d $. v33h125.4 $f term e $. v33h125.5 $f term f $. wff_qeq $a wff qeq a b c d e f $. $}
${ $v a b c d e f $. v33h126.0 $f term a $. v33h126.1 $f term b $. v33h126.2 $f term c $. v33h126.3 $f term d $. v33h126.4 $f term e $. v33h126.5 $f term f $. wff_qle $a wff qle a b c d e f $. $}
${ $v a b c d e f $. v33h127.0 $f term a $. v33h127.1 $f term b $. v33h127.2 $f term c $. v33h127.3 $f term d $. v33h127.4 $f term e $. v33h127.5 $f term f $. wff_qlt $a wff qlt a b c d e f $. $}
${ $v a b c d e f g h i $. v33h128.0 $f term a $. v33h128.1 $f term b $. v33h128.2 $f term c $. v33h128.3 $f term d $. v33h128.4 $f term e $. v33h128.5 $f term f $. v33h128.6 $f term g $. v33h128.7 $f term h $. v33h128.8 $f term i $. wff_qadd $a wff qadd a b c d e f g h i $. $}
${ $v a b c d e f g h i $. v33h129.0 $f term a $. v33h129.1 $f term b $. v33h129.2 $f term c $. v33h129.3 $f term d $. v33h129.4 $f term e $. v33h129.5 $f term f $. v33h129.6 $f term g $. v33h129.7 $f term h $. v33h129.8 $f term i $. wff_qmul $a wff qmul a b c d e f g h i $. $}
${ $v a b c d e f $. v33h130.0 $f term a $. v33h130.1 $f term b $. v33h130.2 $f term c $. v33h130.3 $f term d $. v33h130.4 $f term e $. v33h130.5 $f term f $. wff_qneg $a wff qneg a b c d e f $. $}
${ $v a b c d e $. v33h131.0 $f term a $. v33h131.1 $f term b $. v33h131.2 $f term c $. v33h131.3 $f term d $. v33h131.4 $f term e $. wff_qabs $a wff qabs a b c d e $. $}
${ $v a b c d e f $. v33h132.0 $f term a $. v33h132.1 $f term b $. v33h132.2 $f term c $. v33h132.3 $f term d $. v33h132.4 $f term e $. v33h132.5 $f term f $. wff_ratbetween $a wff ratbetween a b c d e f $. $}
${ $v a b c d e f $. v33h133.0 $f term a $. v33h133.1 $f term b $. v33h133.2 $f term c $. v33h133.3 $f term d $. v33h133.4 $f term e $. v33h133.5 $f term f $. wff_ratabsle $a wff ratabsle a b c d e f $. $}
${ $v a b c d e f $. v33h134.0 $f term a $. v33h134.1 $f term b $. v33h134.2 $f term c $. v33h134.3 $f term d $. v33h134.4 $f term e $. v33h134.5 $f term f $. wff_ratabslt $a wff ratabslt a b c d e f $. $}
${ $v a b c $. v33h135.0 $f term a $. v33h135.1 $f term b $. v33h135.2 $f term c $. wff_sqrtlower $a wff sqrtlower a b c $. $}
${ $v a b c $. v33h136.0 $f term a $. v33h136.1 $f term b $. v33h136.2 $f term c $. wff_sqrtupper $a wff sqrtupper a b c $. $}
${ $v a b c d e $. v33h137.0 $f term a $. v33h137.1 $f term b $. v33h137.2 $f term c $. v33h137.3 $f term d $. v33h137.4 $f term e $. wff_sqrtinterval $a wff sqrtinterval a b c d e $. $}
${ $v a b c d $. v33h138.0 $f term a $. v33h138.1 $f term b $. v33h138.2 $f term c $. v33h138.3 $f term d $. wff_nthrootlower $a wff nthrootlower a b c d $. $}
${ $v a b c d $. v33h139.0 $f term a $. v33h139.1 $f term b $. v33h139.2 $f term c $. v33h139.3 $f term d $. wff_nthrootupper $a wff nthrootupper a b c d $. $}
${ $v a b c d $. v33h140.0 $f term a $. v33h140.1 $f term b $. v33h140.2 $f term c $. v33h140.3 $f term d $. wff_nthrootexact $a wff nthrootexact a b c d $. $}
${ $v a $. v33h141.0 $f term a $. df-positive $a |- iff positive a < 0 a $. $}
${ $v a b $. v33h142.0 $f term a $. v33h142.1 $f term b $. df-ge $a |- iff ge a b le b a $. $}
${ $v a b $. v33h143.0 $f term a $. v33h143.1 $f term b $. df-gt $a |- iff gt a b < b a $. $}
${ $v a b c $. v33h144.0 $f term a $. v33h144.1 $f term b $. v33h144.2 $f term c $. df-between $a |- iff between a b c and le a b le b c $. $}
${ $v a b $. v33h145.0 $f term a $. v33h145.1 $f term b $. df-properdivides $a |- iff properdivides a b and divides a b < a b $. $}
${ $v a b c x0 $. v33h146.0 $f term a $. v33h146.1 $f term b $. v33h146.2 $f term c $. v33h146.3 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. df-gcdrel $a |- iff gcdrel a b c and divides c a and divides c b forall x0 implies and divides x0 a divides x0 b divides x0 c $. $}
${ $v a b c x0 $. v33h147.0 $f term a $. v33h147.1 $f term b $. v33h147.2 $f term c $. v33h147.3 $f var x0 $. $d a x0 $. $d b x0 $. $d c x0 $. df-lcmrel $a |- iff lcmrel a b c and divides a c and divides b c forall x0 implies and divides a x0 divides b x0 divides c x0 $. $}
${ $v a b c $. v33h148.0 $f term a $. v33h148.1 $f term b $. v33h148.2 $f term c $. df-remainder $a |- iff remainder a b c and < c b congruent a c b $. $}
${ $v a b x0 $. v33h149.0 $f term a $. v33h149.1 $f term b $. v33h149.2 $f var x0 $. $d a x0 $. $d b x0 $. df-quadraticresidue $a |- iff quadraticresidue a b and positive b exists x0 congruent * x0 x0 a b $. $}
${ $v a b c x0 x1 $. v33h150.0 $f term a $. v33h150.1 $f term b $. v33h150.2 $f term c $. v33h150.3 $f var x0 $. v33h150.4 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d x0 x1 $. df-valuation $a |- iff valuation a b c and prime a and positive b exists x0 exists x1 and pow a c x0 and pow a S c x1 and divides x0 b not divides x1 b $. $}
${ $v a x0 x1 $. v33h151.0 $f term a $. v33h151.1 $f var x0 $. v33h151.2 $f var x1 $. $d a x0 $. $d a x1 $. $d x0 x1 $. df-perfectpower $a |- iff perfectpower a exists x0 exists x1 and < S 0 x0 and < S 0 x1 pow x0 x1 a $. $}
${ $v a b c x0 x1 x2 $. v33h152.0 $f term a $. v33h152.1 $f term b $. v33h152.2 $f term c $. v33h152.3 $f var x0 $. v33h152.4 $f var x1 $. v33h152.5 $f var x2 $. $d a x0 $. $d a x1 $. $d a x2 $. $d b x0 $. $d b x1 $. $d b x2 $. $d c x0 $. $d c x1 $. $d c x2 $. $d x0 x1 $. $d x0 x2 $. $d x1 x2 $. df-multiplicativeorder $a |- iff multiplicativeorder a b c and < S 0 b and coprime a b and < 0 c and exists x0 and pow a c x0 congruent x0 S 0 b forall x1 implies and < 0 x1 < x1 c exists x2 and pow a x1 x2 not congruent x2 S 0 b $. $}
${ $v a b c d $. v33h153.0 $f term a $. v33h153.1 $f term b $. v33h153.2 $f term c $. v33h153.3 $f term d $. df-seqat $a |- iff seqat a b c d beta a b c d $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h154.0 $f term a $. v33h154.1 $f term b $. v33h154.2 $f term c $. v33h154.3 $f term d $. v33h154.4 $f var x0 $. v33h154.5 $f var x1 $. v33h154.6 $f var x2 $. v33h154.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-arithsum $a |- iff arithsum a b c d exists x0 exists x1 and seqsum x0 x1 c d forall x2 implies < x2 c exists x3 and seqat x0 x1 x2 x3 arithterm a b x2 x3 $. $}
${ $v a b c d x0 x1 x2 x3 $. v33h155.0 $f term a $. v33h155.1 $f term b $. v33h155.2 $f term c $. v33h155.3 $f term d $. v33h155.4 $f var x0 $. v33h155.5 $f var x1 $. v33h155.6 $f var x2 $. v33h155.7 $f var x3 $. $d a x0 $. $d a x1 $. $d a x2 $. $d a x3 $. $d b x0 $. $d b x1 $. $d b x2 $. $d b x3 $. $d c x0 $. $d c x1 $. $d c x2 $. $d c x3 $. $d d x0 $. $d d x1 $. $d d x2 $. $d d x3 $. $d x0 x1 $. $d x0 x2 $. $d x0 x3 $. $d x1 x2 $. $d x1 x3 $. $d x2 x3 $. df-geomseries $a |- iff geomseries a b c d exists x0 exists x1 and seqsum x0 x1 c d forall x2 implies < x2 c exists x3 and seqat x0 x1 x2 x3 geomterm a b x2 x3 $. $}
${ $v a x0 $. v33h156.0 $f term a $. v33h156.1 $f var x0 $. $d a x0 $. df-abundantnumber $a |- iff abundantnumber a and positive a exists x0 and divisorsum a x0 < + a a x0 $. $}
${ $v a x0 $. v33h157.0 $f term a $. v33h157.1 $f var x0 $. $d a x0 $. df-deficientnumber $a |- iff deficientnumber a and positive a exists x0 and divisorsum a x0 < x0 + a a $. $}
${ $v a b c d $. v33h158.0 $f term a $. v33h158.1 $f term b $. v33h158.2 $f term c $. v33h158.3 $f term d $. df-intle $a |- iff intle a b c d le + a d + c b $. $}
${ $v a b c d $. v33h159.0 $f term a $. v33h159.1 $f term b $. v33h159.2 $f term c $. v33h159.3 $f term d $. df-intlt $a |- iff intlt a b c d < + a d + c b $. $}
${ $v a b c d e f $. v33h160.0 $f term a $. v33h160.1 $f term b $. v33h160.2 $f term c $. v33h160.3 $f term d $. v33h160.4 $f term e $. v33h160.5 $f term f $. df-intadd $a |- iff intadd a b c d e f inteq e f + a c + b d $. $}
${ $v a b c d e f $. v33h161.0 $f term a $. v33h161.1 $f term b $. v33h161.2 $f term c $. v33h161.3 $f term d $. v33h161.4 $f term e $. v33h161.5 $f term f $. df-intmul $a |- iff intmul a b c d e f inteq e f + * a c * b d + * a d * b c $. $}
${ $v a b c d $. v33h162.0 $f term a $. v33h162.1 $f term b $. v33h162.2 $f term c $. v33h162.3 $f term d $. df-intneg $a |- iff intneg a b c d inteq c d b a $. $}
${ $v a b c $. v33h163.0 $f term a $. v33h163.1 $f term b $. v33h163.2 $f term c $. df-qvalid $a |- iff qvalid a b c positive c $. $}
${ $v a b c d e f $. v33h164.0 $f term a $. v33h164.1 $f term b $. v33h164.2 $f term c $. v33h164.3 $f term d $. v33h164.4 $f term e $. v33h164.5 $f term f $. df-qeq $a |- iff qeq a b c d e f and positive c and positive f inteq * a f * b f * d c * e c $. $}
${ $v a b c d e f $. v33h165.0 $f term a $. v33h165.1 $f term b $. v33h165.2 $f term c $. v33h165.3 $f term d $. v33h165.4 $f term e $. v33h165.5 $f term f $. df-qle $a |- iff qle a b c d e f and positive c and positive f intle * a f * b f * d c * e c $. $}
${ $v a b c d e f $. v33h166.0 $f term a $. v33h166.1 $f term b $. v33h166.2 $f term c $. v33h166.3 $f term d $. v33h166.4 $f term e $. v33h166.5 $f term f $. df-qlt $a |- iff qlt a b c d e f and positive c and positive f intlt * a f * b f * d c * e c $. $}
${ $v a b c d e f g h i $. v33h167.0 $f term a $. v33h167.1 $f term b $. v33h167.2 $f term c $. v33h167.3 $f term d $. v33h167.4 $f term e $. v33h167.5 $f term f $. v33h167.6 $f term g $. v33h167.7 $f term h $. v33h167.8 $f term i $. df-qadd $a |- iff qadd a b c d e f g h i and qvalid a b c and qvalid d e f and qvalid g h i qeq g h i + * a f * d c + * b f * e c * c f $. $}
${ $v a b c d e f g h i $. v33h168.0 $f term a $. v33h168.1 $f term b $. v33h168.2 $f term c $. v33h168.3 $f term d $. v33h168.4 $f term e $. v33h168.5 $f term f $. v33h168.6 $f term g $. v33h168.7 $f term h $. v33h168.8 $f term i $. df-qmul $a |- iff qmul a b c d e f g h i and qvalid a b c and qvalid d e f and qvalid g h i qeq g h i + * a d * b e + * a e * b d * c f $. $}
${ $v a b c d e f $. v33h169.0 $f term a $. v33h169.1 $f term b $. v33h169.2 $f term c $. v33h169.3 $f term d $. v33h169.4 $f term e $. v33h169.5 $f term f $. df-qneg $a |- iff qneg a b c d e f qeq d e f b a c $. $}
${ $v a b c d e $. v33h170.0 $f term a $. v33h170.1 $f term b $. v33h170.2 $f term c $. v33h170.3 $f term d $. v33h170.4 $f term e $. df-qabs $a |- iff qabs a b c d e and positive e or and le b a qeq a b c d 0 e and le a b qeq b a c d 0 e $. $}
${ $v a b c d e f $. v33h171.0 $f term a $. v33h171.1 $f term b $. v33h171.2 $f term c $. v33h171.3 $f term d $. v33h171.4 $f term e $. v33h171.5 $f term f $. df-ratbetween $a |- iff ratbetween a b c d e f and ratle c d a b ratle a b e f $. $}
${ $v a b c d e f $. v33h172.0 $f term a $. v33h172.1 $f term b $. v33h172.2 $f term c $. v33h172.3 $f term d $. v33h172.4 $f term e $. v33h172.5 $f term f $. df-ratabsle $a |- iff ratabsle a b c d e f and positive b and positive d and positive f and le * f * a d + * f * c b * e * b d le * f * c b + * f * a d * e * b d $. $}
${ $v a b c d e f $. v33h173.0 $f term a $. v33h173.1 $f term b $. v33h173.2 $f term c $. v33h173.3 $f term d $. v33h173.4 $f term e $. v33h173.5 $f term f $. df-ratabslt $a |- iff ratabslt a b c d e f and positive b and positive d and positive f and < * f * a d + * f * c b * e * b d < * f * c b + * f * a d * e * b d $. $}
${ $v a b c $. v33h174.0 $f term a $. v33h174.1 $f term b $. v33h174.2 $f term c $. df-sqrtlower $a |- iff sqrtlower a b c and positive c < * b b * a * c c $. $}
${ $v a b c $. v33h175.0 $f term a $. v33h175.1 $f term b $. v33h175.2 $f term c $. df-sqrtupper $a |- iff sqrtupper a b c and positive c < * a * c c * b b $. $}
${ $v a b c d e $. v33h176.0 $f term a $. v33h176.1 $f term b $. v33h176.2 $f term c $. v33h176.3 $f term d $. v33h176.4 $f term e $. df-sqrtinterval $a |- iff sqrtinterval a b c d e and sqrtlower a b c sqrtupper a d e $. $}
${ $v a b c d x0 x1 $. v33h177.0 $f term a $. v33h177.1 $f term b $. v33h177.2 $f term c $. v33h177.3 $f term d $. v33h177.4 $f var x0 $. v33h177.5 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d d x0 $. $d d x1 $. $d x0 x1 $. df-nthrootlower $a |- iff nthrootlower a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 < x0 * a x1 $. $}
${ $v a b c d x0 x1 $. v33h178.0 $f term a $. v33h178.1 $f term b $. v33h178.2 $f term c $. v33h178.3 $f term d $. v33h178.4 $f var x0 $. v33h178.5 $f var x1 $. $d a x0 $. $d a x1 $. $d b x0 $. $d b x1 $. $d c x0 $. $d c x1 $. $d d x0 $. $d d x1 $. $d x0 x1 $. df-nthrootupper $a |- iff nthrootupper a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 < * a x1 x0 $. $}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.0.v0 $f var v33v0 $.
record.0.v1 $f wff v33v1 $.
record.0.v2 $f wff v33v2 $.
record.0.v3 $f wff v33v3 $.
record.0.v4 $f var v33v4 $.
record.0.v5 $f wff v33v5 $.
record.0.v6 $f wff v33v6 $.
record.0.v7 $f wff v33v7 $.
$d v33v7 v33v4 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.0.h0 $e |- v33v3 $.
record.0.h1 $e |- implies v33v3 implies forall v33v4 implies implies implies v33v5 v33v6 implies v33v7 v33v5 implies implies v33v5 v33v6 implies v33v7 v33v6 implies v33v2 v33v1 $.
record.0 $p |- forall v33v0 implies implies v33v1 v33v2 iff v33v2 v33v1 $=
  logbinopimplies record.0.v1 record.0.v2 wff_logbinop record.0.v0 quant_all logbinopimplies logbinopiff record.0.v1 record.0.v2 wff_logbinop logbinopimplies record.0.v2 record.0.v1 wff_logbinop wff_logbinop wff_quant record.0.v4 quant_all logbinopimplies logbinopimplies logbinopimplies
  record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v5 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop wff_logbinop wff_quant logbinopimplies record.0.v1
  record.0.v2 wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop record.0.v4 quant_all logbinopimplies logbinopimplies
  logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v5 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop wff_logbinop wff_quant logbinopimplies
  logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop
  wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 ax-1 logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7
  wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop
  logbinopimplies record.0.v5 record.0.v7 wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop
  wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 wff_logbinop wff_logbinop logbinopimplies
  logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5
  wff_logbinop wff_logbinop record.0.v7 record.0.v5 record.0.v6 ax-2 logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop
  record.0.v7 wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop ax-1 ax-mp logbinopimplies record.0.v6 record.0.v5 wff_logbinop logbinopimplies logbinopimplies record.0.v6 record.0.v5 wff_logbinop record.0.v7 wff_logbinop logbinopimplies logbinopimplies
  record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop wff_logbinop ax-2 ax-mp ax-mp record.0.v4 logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop
  wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v5 record.0.v7 wff_logbinop
  logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop logbinopimplies record.0.v5 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v7 wff_logbinop ax-2 alpha_2 ax-mp record.0.v3
  logbinopimplies logbinopimplies record.0.v1 record.0.v2 wff_logbinop record.0.v4 quant_all logbinopimplies logbinopimplies logbinopimplies record.0.v6 record.0.v7 wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.0.v5 record.0.v7
  wff_logbinop logbinopimplies record.0.v6 record.0.v5 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_logbinop record.0.h0 record.0.h1 ax-mp ax-mp record.0.v0 logbinopimplies record.0.v1 record.0.v2 wff_logbinop logbinopimplies logbinopiff record.0.v1 record.0.v2
  wff_logbinop logbinopimplies record.0.v2 record.0.v1 wff_logbinop wff_logbinop record.0.v2 record.0.v1 bi3 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.1.v0 $f wff v33v0 $.
record.1.v1 $f var v33v1 $.
record.1.v2 $f wff v33v2 $.
record.1.v3 $f wff v33v3 $.
record.1.v4 $f QUANT v33v4 $.
record.1.v5 $f var v33v5 $.
record.1.v6 $f wff v33v6 $.
record.1.v7 $f wff v33v7 $.
$d v33v5 v33v3 $.
$d v33v1 v33v0 $.
record.1.h0 $e |- v33v3 $.
record.1.h1 $e |- implies iff v33v4 v33v5 v33v6 v33v4 v33v5 v33v7 implies not v33v2 not v33v0 $.
record.1.h2 $e |- iff v33v6 v33v7 $.
record.1 $p |- implies v33v0 forall v33v1 v33v2 $=
  record.1.v1 record.1.v0 record.1.v2 logbinopimplies record.1.v0 wff_not record.1.v2 wff_not wff_logbinop logbinopimplies record.1.v2 record.1.v0 wff_logbinop logbinopiff record.1.v5 record.1.v4 record.1.v7 wff_quant record.1.v5 record.1.v4 record.1.v6 wff_quant
  wff_logbinop logbinopimplies record.1.v0 wff_not record.1.v2 wff_not wff_logbinop record.1.v3 logbinopiff record.1.v5 record.1.v4 record.1.v7 wff_quant record.1.v5 record.1.v4 record.1.v6 wff_quant wff_logbinop record.1.h0 record.1.v5 record.1.v4 record.1.v3
  record.1.v6 record.1.v7 logbinopiff record.1.v7 record.1.v6 wff_logbinop logbinopimplies logbinopiff record.1.v7 record.1.v6 wff_logbinop record.1.v3 wff_logbinop record.1.h2 logbinopiff record.1.v7 record.1.v6 wff_logbinop record.1.v3 ax-1 ax-mp alpha_1
  ax-mp record.1.h1 ax-mp record.1.v2 record.1.v0 ax-3 ax-mp alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.2.v0 $f wff v33v0 $.
record.2.v1 $f term v33v1 $.
record.2.v2 $f term v33v2 $.
record.2.v3 $f term v33v3 $.
record.2.h0 $e |- iff implies positive v33v1 qvalid v33v2 v33v3 v33v1 v33v0 $.
record.2 $p |- v33v0 $=
  logbinopimplies record.2.v2 record.2.v3 record.2.v1 wff_qvalid record.2.v1 wff_positive wff_logbinop record.2.v0 logbinopiff record.2.v1 wff_positive record.2.v2 record.2.v3 record.2.v1 wff_qvalid wff_logbinop logbinopimplies record.2.v2 record.2.v3 record.2.v1 wff_qvalid
  record.2.v1 wff_positive wff_logbinop record.2.v2 record.2.v3 record.2.v1 df-qvalid record.2.v2 record.2.v3 record.2.v1 wff_qvalid record.2.v1 wff_positive bi2 ax-mp logbinopiff record.2.v0 logbinopimplies record.2.v2 record.2.v3 record.2.v1 wff_qvalid
  record.2.v1 wff_positive wff_logbinop wff_logbinop logbinopimplies record.2.v0 logbinopimplies record.2.v2 record.2.v3 record.2.v1 wff_qvalid record.2.v1 wff_positive wff_logbinop wff_logbinop record.2.h0 logbinopimplies record.2.v2 record.2.v3 record.2.v1 wff_qvalid record.2.v1
  wff_positive wff_logbinop record.2.v0 bi1 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 $.
record.3.v0 $f wff v33v0 $.
record.3.v1 $f wff v33v1 $.
record.3.v2 $f wff v33v2 $.
record.3.v3 $f var v33v3 $.
record.3.v4 $f var v33v4 $.
record.3.v5 $f var v33v5 $.
record.3.v6 $f QUANT v33v6 $.
record.3.v7 $f var v33v7 $.
record.3.v8 $f term v33v8 $.
record.3.v9 $f term v33v9 $.
record.3.v10 $f term v33v10 $.
record.3.v11 $f term v33v11 $.
record.3.v12 $f term v33v12 $.
record.3.v13 $f term v33v13 $.
record.3.v14 $f wff v33v14 $.
record.3.v15 $f wff v33v15 $.
$d v33v7 v33v14 $.
$d v33v7 v33v15 $.
$d v33v5 v33v14 $.
$d v33v5 v33v15 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
record.3.h0 $e |- implies v33v1 v33v2 $.
record.3.h1 $e |- implies forall v33v3 forall v33v4 implies implies v33v2 v33v1 iff v33v1 v33v2 implies forall v33v5 iff v33v6 v33v7 qneg v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v6 v33v7 qeq v33v11 v33v12 v33v13 v33v9 v33v8 v33v10 v33v0 $.
record.3 $p |- v33v0 $=
  record.3.v5 quant_all logbinopiff record.3.v7 record.3.v6 record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10 wff_qeq wff_quant record.3.v7 record.3.v6 record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 wff_qneg
  wff_quant wff_logbinop wff_quant record.3.v0 logbinopimplies logbinopimplies record.3.v14 record.3.v15 wff_logbinop record.3.v14 wff_logbinop record.3.v5 quant_all logbinopiff record.3.v7 record.3.v6 record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10
  wff_qeq wff_quant record.3.v7 record.3.v6 record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 wff_qneg wff_quant wff_logbinop wff_quant record.3.v14 record.3.v15 ax-1 record.3.v5 logbinopimplies logbinopimplies record.3.v14 record.3.v15
  wff_logbinop record.3.v14 wff_logbinop logbinopiff record.3.v7 record.3.v6 record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10 wff_qeq wff_quant record.3.v7 record.3.v6 record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13
  wff_qneg wff_quant wff_logbinop record.3.v7 record.3.v6 logbinopimplies logbinopimplies record.3.v14 record.3.v15 wff_logbinop record.3.v14 wff_logbinop record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 wff_qneg record.3.v11 record.3.v12 record.3.v13
  record.3.v9 record.3.v8 record.3.v10 wff_qeq logbinopiff record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10 wff_qeq record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 wff_qneg wff_logbinop logbinopimplies logbinopiff
  record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10 wff_qeq record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 wff_qneg wff_logbinop logbinopimplies logbinopimplies record.3.v14 record.3.v15 wff_logbinop record.3.v14 wff_logbinop
  wff_logbinop record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 df-qneg logbinopiff record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10 wff_qeq record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13
  wff_qneg wff_logbinop logbinopimplies logbinopimplies record.3.v14 record.3.v15 wff_logbinop record.3.v14 wff_logbinop ax-1 ax-mp alpha_1 alpha_2 ax-mp record.3.v3 quant_all record.3.v4 quant_all logbinopimplies logbinopiff record.3.v2 record.3.v1
  wff_logbinop logbinopimplies record.3.v1 record.3.v2 wff_logbinop wff_logbinop wff_quant wff_quant logbinopimplies record.3.v0 record.3.v5 quant_all logbinopiff record.3.v7 record.3.v6 record.3.v11 record.3.v12 record.3.v13 record.3.v9 record.3.v8 record.3.v10 wff_qeq
  wff_quant record.3.v7 record.3.v6 record.3.v8 record.3.v9 record.3.v10 record.3.v11 record.3.v12 record.3.v13 wff_qneg wff_quant wff_logbinop wff_quant wff_logbinop logbinopimplies record.3.v2 record.3.v1 wff_logbinop record.3.v3 quant_all record.3.v4 quant_all
  logbinopimplies logbinopiff record.3.v2 record.3.v1 wff_logbinop logbinopimplies record.3.v1 record.3.v2 wff_logbinop wff_logbinop wff_quant wff_quant record.3.h0 record.3.v3 logbinopimplies record.3.v2 record.3.v1 wff_logbinop record.3.v4 quant_all logbinopimplies logbinopiff
  record.3.v2 record.3.v1 wff_logbinop logbinopimplies record.3.v1 record.3.v2 wff_logbinop wff_logbinop wff_quant record.3.v4 logbinopimplies record.3.v2 record.3.v1 wff_logbinop logbinopimplies logbinopiff record.3.v2 record.3.v1 wff_logbinop logbinopimplies record.3.v1 record.3.v2
  wff_logbinop wff_logbinop record.3.v1 record.3.v2 bi3 alpha_2 alpha_2 ax-mp record.3.h1 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.4.v0 $f wff v33v0 $.
record.4.v1 $f var v33v1 $.
record.4.v2 $f var v33v2 $.
record.4.v3 $f var v33v3 $.
record.4.v4 $f wff v33v4 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.4.h0 $e |- implies not v33v0 not forall v33v1 forall v33v2 forall v33v3 implies v33v4 v33v0 $.
record.4 $p |- iff v33v0 forall v33v1 forall v33v2 forall v33v3 implies v33v4 v33v0 $=
  logbinopimplies record.4.v0 record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant wff_quant wff_logbinop logbinopiff record.4.v1 quant_all record.4.v2 quant_all record.4.v3
  quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant wff_quant record.4.v0 wff_logbinop logbinopimplies record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant
  wff_quant wff_quant wff_not record.4.v0 wff_not wff_logbinop logbinopimplies record.4.v0 record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant wff_quant wff_logbinop
  record.4.h0 record.4.v0 record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant wff_quant ax-3 ax-mp logbinopimplies record.4.v1 quant_all record.4.v2 quant_all
  record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant wff_quant record.4.v0 wff_logbinop logbinopimplies logbinopiff record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4
  wff_logbinop wff_quant wff_quant wff_quant record.4.v0 wff_logbinop logbinopimplies record.4.v0 record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant wff_quant wff_logbinop
  wff_logbinop record.4.v1 record.4.v0 record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant wff_quant record.4.v2 record.4.v0 record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4 wff_logbinop wff_quant
  record.4.v3 record.4.v0 logbinopimplies record.4.v0 record.4.v4 wff_logbinop record.4.v0 record.4.v4 ax-1 alpha_2 alpha_2 alpha_2 record.4.v0 record.4.v1 quant_all record.4.v2 quant_all record.4.v3 quant_all logbinopimplies record.4.v0 record.4.v4
  wff_logbinop wff_quant wff_quant wff_quant bi3 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.5.v0 $f wff v33v0 $.
record.5.v1 $f var v33v1 $.
record.5.v2 $f var v33v2 $.
record.5.v3 $f var v33v3 $.
record.5.v4 $f var v33v4 $.
record.5.v5 $f var v33v5 $.
record.5.v6 $f var v33v6 $.
record.5.v7 $f var v33v7 $.
record.5.v8 $f var v33v8 $.
record.5.v9 $f wff v33v9 $.
record.5.v10 $f wff v33v10 $.
$d v33v10 v33v8 $.
$d v33v10 v33v7 $.
$d v33v10 v33v6 $.
$d v33v10 v33v5 $.
$d v33v10 v33v4 $.
$d v33v10 v33v3 $.
$d v33v10 v33v2 $.
$d v33v10 v33v1 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v9 v33v5 $.
$d v33v9 v33v4 $.
$d v33v9 v33v3 $.
$d v33v9 v33v2 $.
$d v33v9 v33v1 $.
record.5.h0 $e |- implies not v33v10 not v33v9 $.
record.5 $p |- implies v33v0 forall v33v1 forall v33v2 forall v33v3 forall v33v4 forall v33v5 forall v33v6 forall v33v7 forall v33v8 implies v33v9 v33v10 $=
  record.5.v1 quant_all record.5.v2 quant_all record.5.v3 quant_all record.5.v4 quant_all record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant
  wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant logbinopimplies record.5.v1 quant_all record.5.v2 quant_all record.5.v3 quant_all record.5.v4 quant_all record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8
  quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.5.v0 wff_logbinop logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v1
  quant_all record.5.v2 quant_all record.5.v3 quant_all record.5.v4 quant_all record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant wff_quant
  wff_quant wff_quant wff_quant wff_quant wff_quant record.5.h0 record.5.v1 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v2 quant_all record.5.v3 quant_all record.5.v4 quant_all record.5.v5 quant_all record.5.v6
  quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.5.v2 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not
  wff_logbinop record.5.v3 quant_all record.5.v4 quant_all record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant
  wff_quant record.5.v3 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v4 quant_all record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop
  wff_quant wff_quant wff_quant wff_quant wff_quant record.5.v4 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10
  record.5.v9 wff_logbinop wff_quant wff_quant wff_quant wff_quant record.5.v5 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9
  wff_logbinop wff_quant wff_quant wff_quant record.5.v6 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant record.5.v7
  logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant record.5.v8 logbinopimplies record.5.v9 wff_not record.5.v10 wff_not wff_logbinop logbinopimplies record.5.v10
  record.5.v9 wff_logbinop record.5.v10 record.5.v9 ax-3 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 ax-mp record.5.v1 quant_all record.5.v2 quant_all record.5.v3 quant_all record.5.v4 quant_all
  record.5.v5 quant_all record.5.v6 quant_all record.5.v7 quant_all record.5.v8 quant_all logbinopimplies record.5.v10 record.5.v9 wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.5.v0 ax-1
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.6.v0 $f term v33v0 $.
record.6.v1 $f term v33v1 $.
record.6.v2 $f wff v33v2 $.
record.6.v3 $f wff v33v3 $.
record.6.v4 $f var v33v4 $.
$d v33v4 v33v3 $.
record.6.h0 $e |- v33v2 $.
record.6.h1 $e |- implies implies v33v3 forall v33v4 v33v2 le v33v1 v33v0 $.
record.6 $p |- ge v33v0 v33v1 $=
  record.6.v1 record.6.v0 wff_le record.6.v0 record.6.v1 wff_ge logbinopimplies record.6.v4 quant_all record.6.v2 wff_quant record.6.v3 wff_logbinop record.6.v1 record.6.v0 wff_le record.6.v4 record.6.v3 record.6.v2 record.6.v2 logbinopimplies record.6.v2
  record.6.v3 wff_logbinop record.6.h0 record.6.v2 record.6.v3 ax-1 ax-mp alpha_2 record.6.h1 ax-mp logbinopiff record.6.v1 record.6.v0 wff_le record.6.v0 record.6.v1 wff_ge wff_logbinop logbinopimplies record.6.v0 record.6.v1 wff_ge
  record.6.v1 record.6.v0 wff_le wff_logbinop record.6.v0 record.6.v1 df-ge record.6.v0 record.6.v1 wff_ge record.6.v1 record.6.v0 wff_le bi2 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.7.v0 $f wff v33v0 $.
record.7.v1 $f wff v33v1 $.
record.7.v2 $f wff v33v2 $.
record.7.v3 $f term v33v3 $.
record.7.v4 $f term v33v4 $.
record.7.v5 $f wff v33v5 $.
record.7.h0 $e |- implies v33v1 v33v2 $.
record.7.h1 $e |- implies iff ge v33v3 v33v4 le v33v4 v33v3 implies implies implies v33v1 v33v5 implies v33v1 v33v2 v33v0 $.
record.7 $p |- v33v0 $=
  logbinopimplies logbinopimplies record.7.v2 record.7.v1 wff_logbinop logbinopimplies record.7.v5 record.7.v1 wff_logbinop wff_logbinop record.7.v0 logbinopimplies record.7.v2 record.7.v1 wff_logbinop logbinopimplies logbinopimplies record.7.v2 record.7.v1 wff_logbinop logbinopimplies record.7.v5
  record.7.v1 wff_logbinop wff_logbinop record.7.h0 logbinopimplies record.7.v2 record.7.v1 wff_logbinop logbinopimplies record.7.v5 record.7.v1 wff_logbinop ax-1 ax-mp logbinopiff record.7.v4 record.7.v3 wff_le record.7.v3 record.7.v4 wff_ge wff_logbinop
  logbinopimplies record.7.v0 logbinopimplies logbinopimplies record.7.v2 record.7.v1 wff_logbinop logbinopimplies record.7.v5 record.7.v1 wff_logbinop wff_logbinop wff_logbinop record.7.v3 record.7.v4 df-ge record.7.h1 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.8.v0 $f wff v33v0 $.
record.8.v1 $f term v33v1 $.
record.8.v2 $f var v33v2 $.
record.8.v3 $f var v33v3 $.
record.8.v4 $f wff v33v4 $.
record.8.v5 $f var v33v5 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
$d v33v2 v33v1 $.
record.8.h0 $e |- implies implies and positive v33v1 exists v33v2 and divisorsum v33v1 v33v2 < + v33v1 v33v1 v33v2 forall v33v3 abundantnumber v33v1 v33v4 $.
record.8.h1 $e |- implies forall v33v5 v33v4 v33v0 $.
record.8 $p |- v33v0 $=
  record.8.v5 quant_all record.8.v4 wff_quant record.8.v0 logbinopimplies record.8.v3 quant_all record.8.v1 wff_abundantnumber wff_quant logbinopand record.8.v2 quant_ex logbinopand record.8.v1 record.8.v1 binop_plus tbinop record.8.v2 tvar binpred_less_than
  wff_atom record.8.v1 record.8.v2 tvar wff_divisorsum wff_logbinop wff_quant record.8.v1 wff_positive wff_logbinop wff_logbinop record.8.v5 quant_all record.8.v4 wff_quant record.8.v3 logbinopand record.8.v2 quant_ex logbinopand record.8.v1 record.8.v1
  binop_plus tbinop record.8.v2 tvar binpred_less_than wff_atom record.8.v1 record.8.v2 tvar wff_divisorsum wff_logbinop wff_quant record.8.v1 wff_positive wff_logbinop record.8.v1 wff_abundantnumber logbinopiff logbinopand record.8.v2 quant_ex logbinopand
  record.8.v1 record.8.v1 binop_plus tbinop record.8.v2 tvar binpred_less_than wff_atom record.8.v1 record.8.v2 tvar wff_divisorsum wff_logbinop wff_quant record.8.v1 wff_positive wff_logbinop record.8.v1 wff_abundantnumber wff_logbinop logbinopimplies record.8.v1
  wff_abundantnumber logbinopand record.8.v2 quant_ex logbinopand record.8.v1 record.8.v1 binop_plus tbinop record.8.v2 tvar binpred_less_than wff_atom record.8.v1 record.8.v2 tvar wff_divisorsum wff_logbinop wff_quant record.8.v1 wff_positive wff_logbinop
  wff_logbinop record.8.v1 record.8.v2 df-abundantnumber record.8.v1 wff_abundantnumber logbinopand record.8.v2 quant_ex logbinopand record.8.v1 record.8.v1 binop_plus tbinop record.8.v2 tvar binpred_less_than wff_atom record.8.v1 record.8.v2 tvar wff_divisorsum
  wff_logbinop wff_quant record.8.v1 wff_positive wff_logbinop bi2 ax-mp alpha_2 record.8.v5 logbinopimplies record.8.v3 quant_all record.8.v1 wff_abundantnumber wff_quant logbinopand record.8.v2 quant_ex logbinopand record.8.v1 record.8.v1 binop_plus
  tbinop record.8.v2 tvar binpred_less_than wff_atom record.8.v1 record.8.v2 tvar wff_divisorsum wff_logbinop wff_quant record.8.v1 wff_positive wff_logbinop wff_logbinop record.8.v4 record.8.h0 alpha_2 ax-mp record.8.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.9.v0 $f wff v33v0 $.
record.9.v1 $f wff v33v1 $.
record.9.v2 $f wff v33v2 $.
record.9.v3 $f wff v33v3 $.
record.9.v4 $f wff v33v4 $.
record.9.h0 $e |- implies implies implies iff v33v3 v33v4 v33v3 implies iff v33v3 v33v4 v33v4 implies v33v0 implies v33v1 v33v2 $.
record.9 $p |- implies implies implies implies v33v0 v33v1 v33v0 implies v33v0 v33v1 implies implies implies v33v0 v33v1 v33v0 v33v2 $=
  logbinopimplies logbinopimplies record.9.v2 logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop logbinopimplies record.9.v0 logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v2 logbinopimplies record.9.v0 logbinopimplies
  record.9.v1 record.9.v0 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v1 record.9.v0 wff_logbinop logbinopimplies record.9.v0 logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v2
  record.9.v0 wff_logbinop logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v2 logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop logbinopimplies record.9.v0 logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop
  wff_logbinop logbinopimplies logbinopimplies record.9.v2 record.9.v1 wff_logbinop record.9.v0 wff_logbinop logbinopimplies logbinopimplies record.9.v2 record.9.v0 wff_logbinop logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v4 logbinopiff
  record.9.v4 record.9.v3 wff_logbinop wff_logbinop logbinopimplies record.9.v3 logbinopiff record.9.v4 record.9.v3 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v2 record.9.v1 wff_logbinop record.9.v0 wff_logbinop logbinopimplies logbinopimplies record.9.v4
  record.9.v3 wff_logbinop logbinopiff record.9.v4 record.9.v3 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.9.v4 logbinopiff record.9.v4 record.9.v3 wff_logbinop wff_logbinop logbinopimplies record.9.v3 logbinopiff record.9.v4 record.9.v3 wff_logbinop wff_logbinop
  wff_logbinop record.9.v3 record.9.v4 bi1 logbinopiff record.9.v4 record.9.v3 wff_logbinop record.9.v3 record.9.v4 ax-2 ax-mp record.9.h0 ax-mp record.9.v0 record.9.v1 record.9.v2 ax-2 ax-mp logbinopimplies record.9.v1 record.9.v0
  wff_logbinop record.9.v0 record.9.v2 ax-2 ax-mp logbinopimplies record.9.v0 logbinopimplies record.9.v1 record.9.v0 wff_logbinop wff_logbinop logbinopimplies record.9.v1 record.9.v0 wff_logbinop record.9.v2 ax-2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.10.v0 $f wff v33v0 $.
record.10.v1 $f wff v33v1 $.
record.10.v2 $f wff v33v2 $.
record.10.v3 $f wff v33v3 $.
record.10.v4 $f var v33v4 $.
record.10.v5 $f wff v33v5 $.
record.10.v6 $f wff v33v6 $.
$d v33v4 v33v2 $.
record.10.h0 $e |- implies v33v2 v33v3 $.
record.10.h1 $e |- implies implies v33v2 forall v33v4 v33v3 implies implies iff v33v5 v33v6 implies v33v6 v33v5 iff v33v0 v33v1 $.
record.10 $p |- iff v33v0 v33v1 $=
  logbinopimplies logbinopimplies record.10.v5 record.10.v6 wff_logbinop logbinopiff record.10.v6 record.10.v5 wff_logbinop wff_logbinop logbinopiff record.10.v1 record.10.v0 wff_logbinop record.10.v5 record.10.v6 bi2 logbinopimplies record.10.v4 quant_all record.10.v3 wff_quant
  record.10.v2 wff_logbinop logbinopimplies logbinopiff record.10.v1 record.10.v0 wff_logbinop logbinopimplies logbinopimplies record.10.v5 record.10.v6 wff_logbinop logbinopiff record.10.v6 record.10.v5 wff_logbinop wff_logbinop wff_logbinop record.10.v4 record.10.v2 record.10.v3 record.10.h0
  alpha_2 record.10.h1 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.11.v0 $f wff v33v0 $.
record.11.v1 $f wff v33v1 $.
record.11.v2 $f wff v33v2 $.
record.11.v3 $f wff v33v3 $.
record.11.v4 $f var v33v4 $.
record.11.v5 $f wff v33v5 $.
record.11.v6 $f var v33v6 $.
$d v33v6 v33v4 $.
$d v33v6 v33v3 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
record.11.h0 $e |- implies not v33v1 not v33v2 $.
record.11.h1 $e |- implies implies v33v3 forall v33v4 implies v33v2 v33v1 v33v5 $.
record.11.h2 $e |- implies forall v33v6 v33v5 v33v0 $.
record.11 $p |- v33v0 $=
  record.11.v6 quant_all record.11.v5 wff_quant record.11.v0 logbinopimplies record.11.v4 quant_all logbinopimplies record.11.v1 record.11.v2 wff_logbinop wff_quant record.11.v3 wff_logbinop record.11.v6 quant_all record.11.v5 wff_quant record.11.v4 quant_all logbinopimplies
  record.11.v1 record.11.v2 wff_logbinop wff_quant logbinopimplies record.11.v4 quant_all logbinopimplies record.11.v1 record.11.v2 wff_logbinop wff_quant record.11.v3 wff_logbinop logbinopimplies record.11.v2 wff_not record.11.v1 wff_not wff_logbinop record.11.v4 quant_all
  logbinopimplies record.11.v1 record.11.v2 wff_logbinop wff_quant record.11.h0 record.11.v4 logbinopimplies record.11.v2 wff_not record.11.v1 wff_not wff_logbinop logbinopimplies record.11.v1 record.11.v2 wff_logbinop record.11.v1 record.11.v2 ax-3 alpha_2 ax-mp
  record.11.v4 quant_all logbinopimplies record.11.v1 record.11.v2 wff_logbinop wff_quant record.11.v3 ax-1 ax-mp record.11.v6 logbinopimplies record.11.v4 quant_all logbinopimplies record.11.v1 record.11.v2 wff_logbinop wff_quant record.11.v3 wff_logbinop record.11.v5
  record.11.h1 alpha_2 ax-mp record.11.h2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.12.v0 $f wff v33v0 $.
record.12.v1 $f wff v33v1 $.
record.12.v2 $f wff v33v2 $.
record.12.v3 $f wff v33v3 $.
record.12.v4 $f wff v33v4 $.
record.12.v5 $f wff v33v5 $.
record.12.v6 $f var v33v6 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v6 v33v3 $.
record.12.h0 $e |- v33v1 $.
record.12.h1 $e |- implies v33v1 v33v2 $.
record.12.h2 $e |- implies v33v3 implies v33v4 v33v5 $.
record.12.h3 $e |- implies forall v33v6 v33v2 v33v0 $.
record.12 $p |- v33v0 $=
  record.12.v6 quant_all record.12.v2 wff_quant record.12.v0 logbinopimplies logbinopimplies record.12.v5 record.12.v4 wff_logbinop record.12.v3 wff_logbinop record.12.v6 quant_all record.12.v2 wff_quant record.12.h2 record.12.v6 logbinopimplies logbinopimplies record.12.v5 record.12.v4
  wff_logbinop record.12.v3 wff_logbinop record.12.v2 record.12.v2 logbinopimplies record.12.v2 logbinopimplies logbinopimplies record.12.v5 record.12.v4 wff_logbinop record.12.v3 wff_logbinop wff_logbinop record.12.v1 record.12.v2 record.12.h0 record.12.h1 ax-mp record.12.v2 logbinopimplies
  logbinopimplies record.12.v5 record.12.v4 wff_logbinop record.12.v3 wff_logbinop ax-1 ax-mp alpha_2 ax-mp record.12.h3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 $.
record.13.v0 $f wff v33v0 $.
record.13.v1 $f QUANT v33v1 $.
record.13.v2 $f var v33v2 $.
record.13.v3 $f QUANT v33v3 $.
record.13.v4 $f var v33v4 $.
record.13.v5 $f term v33v5 $.
record.13.v6 $f term v33v6 $.
record.13.v7 $f term v33v7 $.
record.13.v8 $f term v33v8 $.
record.13.v9 $f term v33v9 $.
record.13.v10 $f wff v33v10 $.
record.13.v11 $f var v33v11 $.
record.13.v12 $f var v33v12 $.
record.13.v13 $f var v33v13 $.
record.13.v14 $f wff v33v14 $.
record.13.v15 $f wff v33v15 $.
$d v33v13 v33v9 $.
$d v33v13 v33v8 $.
$d v33v13 v33v7 $.
$d v33v13 v33v6 $.
$d v33v13 v33v5 $.
$d v33v13 v33v4 $.
$d v33v13 v33v3 $.
$d v33v13 v33v2 $.
$d v33v13 v33v1 $.
$d v33v12 v33v9 $.
$d v33v12 v33v8 $.
$d v33v12 v33v7 $.
$d v33v12 v33v6 $.
$d v33v12 v33v5 $.
$d v33v12 v33v4 $.
$d v33v12 v33v3 $.
$d v33v12 v33v2 $.
$d v33v12 v33v1 $.
$d v33v11 v33v9 $.
$d v33v11 v33v8 $.
$d v33v11 v33v7 $.
$d v33v11 v33v6 $.
$d v33v11 v33v5 $.
$d v33v11 v33v4 $.
$d v33v11 v33v3 $.
$d v33v11 v33v2 $.
$d v33v11 v33v1 $.
$d v33v4 v33v14 $.
$d v33v4 v33v15 $.
$d v33v2 v33v14 $.
$d v33v2 v33v15 $.
record.13.h0 $e |- implies iff v33v1 v33v2 v33v3 v33v4 sqrtinterval v33v5 v33v6 v33v7 v33v8 v33v9 v33v1 v33v2 v33v3 v33v4 and sqrtlower v33v5 v33v6 v33v7 sqrtupper v33v5 v33v8 v33v9 v33v10 $.
record.13.h1 $e |- implies forall v33v11 forall v33v12 forall v33v13 v33v10 v33v0 $.
record.13 $p |- v33v0 $=
  record.13.v11 quant_all record.13.v12 quant_all record.13.v13 quant_all record.13.v10 wff_quant wff_quant wff_quant record.13.v0 logbinopiff record.13.v2 record.13.v1 record.13.v4 record.13.v3 logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5
  record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop wff_quant wff_quant record.13.v2 record.13.v1 record.13.v4 record.13.v3 record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_quant wff_quant wff_logbinop record.13.v11 quant_all record.13.v12
  quant_all record.13.v13 quant_all record.13.v10 wff_quant wff_quant wff_quant logbinopimplies logbinopimplies record.13.v14 record.13.v15 wff_logbinop record.13.v14 wff_logbinop logbinopiff record.13.v2 record.13.v1 record.13.v4 record.13.v3 logbinopand record.13.v5 record.13.v8
  record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop wff_quant wff_quant record.13.v2 record.13.v1 record.13.v4 record.13.v3 record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_quant wff_quant wff_logbinop
  record.13.v14 record.13.v15 ax-1 record.13.v2 record.13.v1 logbinopimplies logbinopimplies record.13.v14 record.13.v15 wff_logbinop record.13.v14 wff_logbinop record.13.v4 record.13.v3 record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_quant record.13.v4
  record.13.v3 logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop wff_quant record.13.v4 record.13.v3 logbinopimplies logbinopimplies record.13.v14 record.13.v15 wff_logbinop record.13.v14 wff_logbinop record.13.v5
  record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop logbinopiff logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5
  record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_logbinop logbinopimplies logbinopiff logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower
  wff_logbinop record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_logbinop logbinopimplies logbinopimplies record.13.v14 record.13.v15 wff_logbinop record.13.v14 wff_logbinop wff_logbinop record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 df-sqrtinterval
  logbinopiff logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_logbinop logbinopimplies logbinopimplies record.13.v14 record.13.v15
  wff_logbinop record.13.v14 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 ax-mp record.13.v11 logbinopiff record.13.v2 record.13.v1 record.13.v4 record.13.v3 logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7
  wff_sqrtlower wff_logbinop wff_quant wff_quant record.13.v2 record.13.v1 record.13.v4 record.13.v3 record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_quant wff_quant wff_logbinop record.13.v12 quant_all record.13.v13 quant_all record.13.v10
  wff_quant wff_quant record.13.v12 logbinopiff record.13.v2 record.13.v1 record.13.v4 record.13.v3 logbinopand record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop wff_quant wff_quant record.13.v2 record.13.v1
  record.13.v4 record.13.v3 record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_quant wff_quant wff_logbinop record.13.v13 quant_all record.13.v10 wff_quant record.13.v13 logbinopiff record.13.v2 record.13.v1 record.13.v4 record.13.v3 logbinopand
  record.13.v5 record.13.v8 record.13.v9 wff_sqrtupper record.13.v5 record.13.v6 record.13.v7 wff_sqrtlower wff_logbinop wff_quant wff_quant record.13.v2 record.13.v1 record.13.v4 record.13.v3 record.13.v5 record.13.v6 record.13.v7 record.13.v8 record.13.v9 wff_sqrtinterval wff_quant
  wff_quant wff_logbinop record.13.v10 record.13.h0 alpha_2 alpha_2 alpha_2 ax-mp record.13.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.14.v0 $f wff v33v0 $.
record.14.v1 $f var v33v1 $.
record.14.v2 $f wff v33v2 $.
record.14.v3 $f var v33v3 $.
record.14.v4 $f term v33v4 $.
record.14.v5 $f var v33v5 $.
record.14.v6 $f var v33v6 $.
record.14.v7 $f wff v33v7 $.
record.14.v8 $f wff v33v8 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v3 v33v7 $.
$d v33v3 v33v8 $.
$d v33v1 v33v0 $.
record.14.h0 $e |- implies forall v33v3 iff perfectpower v33v4 exists v33v5 exists v33v6 and < S 0 v33v5 and < S 0 v33v6 pow v33v5 v33v6 v33v4 implies v33v0 v33v2 $.
record.14 $p |- implies v33v0 forall v33v1 v33v2 $=
  record.14.v1 record.14.v0 record.14.v2 record.14.v3 quant_all logbinopiff record.14.v5 quant_ex record.14.v6 quant_ex logbinopand logbinopand record.14.v5 tvar record.14.v6 tvar record.14.v4 wff_pow tzero tsucc record.14.v6 tvar
  binpred_less_than wff_atom wff_logbinop tzero tsucc record.14.v5 tvar binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.14.v4 wff_perfectpower wff_logbinop wff_quant logbinopimplies record.14.v2 record.14.v0 wff_logbinop logbinopimplies logbinopimplies
  record.14.v7 record.14.v8 wff_logbinop record.14.v7 wff_logbinop record.14.v3 quant_all logbinopiff record.14.v5 quant_ex record.14.v6 quant_ex logbinopand logbinopand record.14.v5 tvar record.14.v6 tvar record.14.v4 wff_pow tzero tsucc
  record.14.v6 tvar binpred_less_than wff_atom wff_logbinop tzero tsucc record.14.v5 tvar binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.14.v4 wff_perfectpower wff_logbinop wff_quant record.14.v7 record.14.v8 ax-1 record.14.v3
  logbinopimplies logbinopimplies record.14.v7 record.14.v8 wff_logbinop record.14.v7 wff_logbinop logbinopiff record.14.v5 quant_ex record.14.v6 quant_ex logbinopand logbinopand record.14.v5 tvar record.14.v6 tvar record.14.v4 wff_pow tzero tsucc
  record.14.v6 tvar binpred_less_than wff_atom wff_logbinop tzero tsucc record.14.v5 tvar binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.14.v4 wff_perfectpower wff_logbinop logbinopiff record.14.v5 quant_ex record.14.v6 quant_ex
  logbinopand logbinopand record.14.v5 tvar record.14.v6 tvar record.14.v4 wff_pow tzero tsucc record.14.v6 tvar binpred_less_than wff_atom wff_logbinop tzero tsucc record.14.v5 tvar binpred_less_than wff_atom wff_logbinop
  wff_quant wff_quant record.14.v4 wff_perfectpower wff_logbinop logbinopimplies logbinopiff record.14.v5 quant_ex record.14.v6 quant_ex logbinopand logbinopand record.14.v5 tvar record.14.v6 tvar record.14.v4 wff_pow tzero tsucc record.14.v6
  tvar binpred_less_than wff_atom wff_logbinop tzero tsucc record.14.v5 tvar binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.14.v4 wff_perfectpower wff_logbinop logbinopimplies logbinopimplies record.14.v7 record.14.v8 wff_logbinop record.14.v7
  wff_logbinop wff_logbinop record.14.v4 record.14.v5 record.14.v6 df-perfectpower logbinopiff record.14.v5 quant_ex record.14.v6 quant_ex logbinopand logbinopand record.14.v5 tvar record.14.v6 tvar record.14.v4 wff_pow tzero tsucc record.14.v6
  tvar binpred_less_than wff_atom wff_logbinop tzero tsucc record.14.v5 tvar binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.14.v4 wff_perfectpower wff_logbinop logbinopimplies logbinopimplies record.14.v7 record.14.v8 wff_logbinop record.14.v7
  wff_logbinop ax-1 ax-mp alpha_2 ax-mp record.14.h0 ax-mp alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.15.v0 $f var v33v0 $.
record.15.v1 $f wff v33v1 $.
record.15.v2 $f QUANT v33v2 $.
record.15.v3 $f var v33v3 $.
record.15.v4 $f wff v33v4 $.
record.15.v5 $f wff v33v5 $.
$d v33v5 v33v0 $.
$d v33v4 v33v0 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.15.h0 $e |- implies implies v33v1 iff v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 implies iff v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 v33v1 $.
record.15.h1 $e |- iff v33v4 v33v5 $.
record.15 $p |- forall v33v0 iff v33v1 iff v33v2 v33v3 v33v4 v33v2 v33v3 v33v5 $=
  logbinopimplies record.15.v1 logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop wff_logbinop record.15.v0 quant_all logbinopiff logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3
  record.15.v2 record.15.v4 wff_quant wff_logbinop record.15.v1 wff_logbinop wff_quant logbinopimplies logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop record.15.v1 wff_logbinop logbinopimplies record.15.v1
  logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop wff_logbinop record.15.v3 record.15.v2 record.15.v1 record.15.v4 record.15.v5 logbinopiff record.15.v5 record.15.v4 wff_logbinop logbinopimplies logbinopiff
  record.15.v5 record.15.v4 wff_logbinop record.15.v1 wff_logbinop record.15.h1 logbinopiff record.15.v5 record.15.v4 wff_logbinop record.15.v1 ax-1 ax-mp alpha_1 record.15.h0 ax-mp record.15.v0 logbinopimplies record.15.v1 logbinopiff record.15.v3 record.15.v2
  record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop wff_logbinop logbinopiff logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop record.15.v1 wff_logbinop logbinopimplies
  logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop record.15.v1 wff_logbinop logbinopimplies logbinopiff logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4
  wff_quant wff_logbinop record.15.v1 wff_logbinop logbinopimplies record.15.v1 logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop wff_logbinop wff_logbinop record.15.v3 record.15.v2 record.15.v1 record.15.v4
  record.15.v5 logbinopiff record.15.v5 record.15.v4 wff_logbinop logbinopimplies logbinopiff record.15.v5 record.15.v4 wff_logbinop record.15.v1 wff_logbinop record.15.h1 logbinopiff record.15.v5 record.15.v4 wff_logbinop record.15.v1 ax-1 ax-mp alpha_1 record.15.v1
  logbinopiff record.15.v3 record.15.v2 record.15.v5 wff_quant record.15.v3 record.15.v2 record.15.v4 wff_quant wff_logbinop bi3 ax-mp alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.16.v0 $f wff v33v0 $.
record.16.v1 $f wff v33v1 $.
record.16.v2 $f wff v33v2 $.
record.16.v3 $f var v33v3 $.
record.16.v4 $f var v33v4 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v3 v33v2 $.
record.16.h0 $e |- v33v1 $.
record.16.h1 $e |- implies iff implies v33v2 forall v33v3 v33v1 forall v33v4 implies implies forall v33v3 v33v1 v33v2 iff v33v2 forall v33v3 v33v1 v33v0 $.
record.16 $p |- v33v0 $=
  logbinopiff record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant logbinopimplies record.16.v3
  quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop wff_logbinop record.16.v0 logbinopimplies logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1
  wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant wff_logbinop logbinopiff record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant
  record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop wff_logbinop logbinopimplies record.16.v3 quant_all
  record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop
  logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant wff_logbinop record.16.v3 record.16.v2 record.16.v1 record.16.v1 logbinopimplies record.16.v1 record.16.v2 wff_logbinop record.16.h0 record.16.v1 record.16.v2 ax-1
  ax-mp alpha_2 logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3
  quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant ax-1 ax-mp logbinopimplies record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3
  quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all
  record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop wff_logbinop logbinopimplies
  logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1
  wff_quant wff_logbinop wff_logbinop wff_quant wff_logbinop wff_logbinop record.16.v4 logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop
  logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant bi3 alpha_2 logbinopimplies record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop
  record.16.v4 quant_all logbinopimplies logbinopiff record.16.v3 quant_all record.16.v1 wff_quant record.16.v2 wff_logbinop logbinopimplies record.16.v2 record.16.v3 quant_all record.16.v1 wff_quant wff_logbinop wff_logbinop wff_quant bi3 ax-mp ax-mp
  record.16.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.17.v0 $f wff v33v0 $.
record.17.v1 $f term v33v1 $.
record.17.v2 $f term v33v2 $.
record.17.v3 $f term v33v3 $.
record.17.v4 $f term v33v4 $.
record.17.v5 $f var v33v5 $.
record.17.v6 $f term v33v6 $.
record.17.v7 $f term v33v7 $.
record.17.v8 $f term v33v8 $.
record.17.v9 $f term v33v9 $.
$d v33v9 v33v5 $.
$d v33v8 v33v5 $.
$d v33v7 v33v5 $.
$d v33v6 v33v5 $.
record.17.h0 $e |- implies iff intle v33v1 v33v2 v33v3 v33v4 le + v33v1 v33v4 + v33v3 v33v2 implies forall v33v5 implies ratle v33v6 v33v7 v33v8 v33v9 and < 0 v33v7 and < 0 v33v9 le * v33v6 v33v9 * v33v8 v33v7 v33v0 $.
record.17 $p |- v33v0 $=
  record.17.v5 quant_all logbinopimplies logbinopand logbinopand record.17.v6 record.17.v9 binop_times tbinop record.17.v8 record.17.v7 binop_times tbinop wff_le tzero record.17.v9 binpred_less_than wff_atom wff_logbinop tzero record.17.v7 binpred_less_than
  wff_atom wff_logbinop record.17.v6 record.17.v7 record.17.v8 record.17.v9 wff_ratle wff_logbinop wff_quant record.17.v0 logbinopiff logbinopand logbinopand record.17.v6 record.17.v9 binop_times tbinop record.17.v8 record.17.v7 binop_times tbinop wff_le
  tzero record.17.v9 binpred_less_than wff_atom wff_logbinop tzero record.17.v7 binpred_less_than wff_atom wff_logbinop record.17.v6 record.17.v7 record.17.v8 record.17.v9 wff_ratle wff_logbinop record.17.v5 quant_all logbinopimplies logbinopand logbinopand record.17.v6
  record.17.v9 binop_times tbinop record.17.v8 record.17.v7 binop_times tbinop wff_le tzero record.17.v9 binpred_less_than wff_atom wff_logbinop tzero record.17.v7 binpred_less_than wff_atom wff_logbinop record.17.v6 record.17.v7 record.17.v8 record.17.v9
  wff_ratle wff_logbinop wff_quant record.17.v6 record.17.v7 record.17.v8 record.17.v9 df-ratle record.17.v5 logbinopiff logbinopand logbinopand record.17.v6 record.17.v9 binop_times tbinop record.17.v8 record.17.v7 binop_times tbinop wff_le tzero
  record.17.v9 binpred_less_than wff_atom wff_logbinop tzero record.17.v7 binpred_less_than wff_atom wff_logbinop record.17.v6 record.17.v7 record.17.v8 record.17.v9 wff_ratle wff_logbinop logbinopimplies logbinopand logbinopand record.17.v6 record.17.v9 binop_times tbinop
  record.17.v8 record.17.v7 binop_times tbinop wff_le tzero record.17.v9 binpred_less_than wff_atom wff_logbinop tzero record.17.v7 binpred_less_than wff_atom wff_logbinop record.17.v6 record.17.v7 record.17.v8 record.17.v9 wff_ratle wff_logbinop record.17.v6
  record.17.v7 record.17.v8 record.17.v9 wff_ratle logbinopand logbinopand record.17.v6 record.17.v9 binop_times tbinop record.17.v8 record.17.v7 binop_times tbinop wff_le tzero record.17.v9 binpred_less_than wff_atom wff_logbinop tzero record.17.v7
  binpred_less_than wff_atom wff_logbinop bi1 alpha_2 ax-mp logbinopiff record.17.v1 record.17.v4 binop_plus tbinop record.17.v3 record.17.v2 binop_plus tbinop wff_le record.17.v1 record.17.v2 record.17.v3 record.17.v4 wff_intle wff_logbinop
  logbinopimplies record.17.v0 record.17.v5 quant_all logbinopimplies logbinopand logbinopand record.17.v6 record.17.v9 binop_times tbinop record.17.v8 record.17.v7 binop_times tbinop wff_le tzero record.17.v9 binpred_less_than wff_atom wff_logbinop tzero
  record.17.v7 binpred_less_than wff_atom wff_logbinop record.17.v6 record.17.v7 record.17.v8 record.17.v9 wff_ratle wff_logbinop wff_quant wff_logbinop record.17.v1 record.17.v2 record.17.v3 record.17.v4 df-intle record.17.h0 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.18.v0 $f term v33v0 $.
record.18.v1 $f term v33v1 $.
record.18.v2 $f term v33v2 $.
record.18.v3 $f term v33v3 $.
record.18.v4 $f term v33v4 $.
record.18.v5 $f term v33v5 $.
record.18.v6 $f wff v33v6 $.
record.18.v7 $f term v33v7 $.
record.18.v8 $f term v33v8 $.
record.18.v9 $f term v33v9 $.
record.18.v10 $f term v33v10 $.
record.18.h0 $e |- v33v6 $.
record.18.h1 $e |- implies implies le + v33v7 v33v8 + v33v9 v33v10 intle v33v7 v33v10 v33v9 v33v8 implies v33v6 intadd v33v2 v33v4 v33v3 v33v5 v33v0 v33v1 $.
record.18 $p |- inteq v33v0 v33v1 + v33v2 v33v3 + v33v4 v33v5 $=
  record.18.v2 record.18.v4 record.18.v3 record.18.v5 record.18.v0 record.18.v1 wff_intadd record.18.v0 record.18.v1 record.18.v2 record.18.v3 binop_plus tbinop record.18.v4 record.18.v5 binop_plus tbinop wff_inteq record.18.v6 record.18.v2 record.18.v4 record.18.v3
  record.18.v5 record.18.v0 record.18.v1 wff_intadd record.18.h0 logbinopimplies record.18.v7 record.18.v10 record.18.v9 record.18.v8 wff_intle record.18.v7 record.18.v8 binop_plus tbinop record.18.v9 record.18.v10 binop_plus tbinop wff_le wff_logbinop logbinopimplies
  record.18.v2 record.18.v4 record.18.v3 record.18.v5 record.18.v0 record.18.v1 wff_intadd record.18.v6 wff_logbinop logbinopiff record.18.v7 record.18.v8 binop_plus tbinop record.18.v9 record.18.v10 binop_plus tbinop wff_le record.18.v7 record.18.v10 record.18.v9
  record.18.v8 wff_intle wff_logbinop logbinopimplies record.18.v7 record.18.v10 record.18.v9 record.18.v8 wff_intle record.18.v7 record.18.v8 binop_plus tbinop record.18.v9 record.18.v10 binop_plus tbinop wff_le wff_logbinop record.18.v7 record.18.v10 record.18.v9
  record.18.v8 df-intle record.18.v7 record.18.v10 record.18.v9 record.18.v8 wff_intle record.18.v7 record.18.v8 binop_plus tbinop record.18.v9 record.18.v10 binop_plus tbinop wff_le bi2 ax-mp record.18.h1 ax-mp ax-mp logbinopiff
  record.18.v0 record.18.v1 record.18.v2 record.18.v3 binop_plus tbinop record.18.v4 record.18.v5 binop_plus tbinop wff_inteq record.18.v2 record.18.v4 record.18.v3 record.18.v5 record.18.v0 record.18.v1 wff_intadd wff_logbinop logbinopimplies record.18.v0 record.18.v1
  record.18.v2 record.18.v3 binop_plus tbinop record.18.v4 record.18.v5 binop_plus tbinop wff_inteq record.18.v2 record.18.v4 record.18.v3 record.18.v5 record.18.v0 record.18.v1 wff_intadd wff_logbinop record.18.v2 record.18.v4 record.18.v3 record.18.v5 record.18.v0
  record.18.v1 df-intadd record.18.v2 record.18.v4 record.18.v3 record.18.v5 record.18.v0 record.18.v1 wff_intadd record.18.v0 record.18.v1 record.18.v2 record.18.v3 binop_plus tbinop record.18.v4 record.18.v5 binop_plus tbinop wff_inteq bi1 ax-mp
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.19.v0 $f wff v33v0 $.
record.19.v1 $f wff v33v1 $.
record.19.v2 $f var v33v2 $.
record.19.v3 $f wff v33v3 $.
record.19.v4 $f term v33v4 $.
record.19.v5 $f term v33v5 $.
record.19.v6 $f term v33v6 $.
record.19.v7 $f term v33v7 $.
$d v33v2 v33v1 $.
record.19 $p |- implies v33v0 implies v33v1 forall v33v2 implies v33v3 iff intlt v33v4 v33v5 v33v6 v33v7 < + v33v4 v33v7 + v33v6 v33v5 $=
  logbinopimplies record.19.v2 quant_all logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom record.19.v4 record.19.v5 record.19.v6 record.19.v7 wff_intlt wff_logbinop record.19.v3
  wff_logbinop wff_quant record.19.v1 wff_logbinop logbinopimplies logbinopimplies record.19.v2 quant_all logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom record.19.v4 record.19.v5
  record.19.v6 record.19.v7 wff_intlt wff_logbinop record.19.v3 wff_logbinop wff_quant record.19.v1 wff_logbinop record.19.v0 wff_logbinop record.19.v2 record.19.v1 logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus
  tbinop binpred_less_than wff_atom record.19.v4 record.19.v5 record.19.v6 record.19.v7 wff_intlt wff_logbinop record.19.v3 wff_logbinop logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than
  wff_atom record.19.v4 record.19.v5 record.19.v6 record.19.v7 wff_intlt wff_logbinop record.19.v3 wff_logbinop logbinopimplies logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom
  record.19.v4 record.19.v5 record.19.v6 record.19.v7 wff_intlt wff_logbinop record.19.v3 wff_logbinop record.19.v1 wff_logbinop logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom record.19.v4
  record.19.v5 record.19.v6 record.19.v7 wff_intlt wff_logbinop logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom record.19.v4 record.19.v5 record.19.v6 record.19.v7 wff_intlt
  wff_logbinop record.19.v3 wff_logbinop record.19.v4 record.19.v5 record.19.v6 record.19.v7 df-intlt logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom record.19.v4 record.19.v5 record.19.v6
  record.19.v7 wff_intlt wff_logbinop record.19.v3 ax-1 ax-mp logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than wff_atom record.19.v4 record.19.v5 record.19.v6 record.19.v7
  wff_intlt wff_logbinop record.19.v3 wff_logbinop record.19.v1 ax-1 ax-mp alpha_2 logbinopimplies record.19.v2 quant_all logbinopimplies logbinopiff record.19.v4 record.19.v7 binop_plus tbinop record.19.v6 record.19.v5 binop_plus tbinop binpred_less_than
  wff_atom record.19.v4 record.19.v5 record.19.v6 record.19.v7 wff_intlt wff_logbinop record.19.v3 wff_logbinop wff_quant record.19.v1 wff_logbinop record.19.v0 ax-1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.20.v0 $f var v33v0 $.
record.20.v1 $f var v33v1 $.
record.20.v2 $f var v33v2 $.
record.20.v3 $f var v33v3 $.
record.20.v4 $f var v33v4 $.
record.20.v5 $f var v33v5 $.
record.20.v6 $f term v33v6 $.
record.20.v7 $f wff v33v7 $.
record.20.v8 $f wff v33v8 $.
$d v33v6 v33v5 $.
$d v33v5 v33v7 $.
$d v33v5 v33v8 $.
$d v33v4 v33v7 $.
$d v33v4 v33v8 $.
$d v33v3 v33v7 $.
$d v33v3 v33v8 $.
$d v33v2 v33v7 $.
$d v33v2 v33v8 $.
$d v33v1 v33v7 $.
$d v33v1 v33v8 $.
$d v33v0 v33v7 $.
$d v33v0 v33v8 $.
record.20 $p |- forall v33v0 forall v33v1 forall v33v2 forall v33v3 forall v33v4 forall v33v5 implies positive v33v6 < 0 v33v6 $=
  logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop record.20.v0 quant_all record.20.v1 quant_all record.20.v2 quant_all record.20.v3 quant_all record.20.v4 quant_all record.20.v5 quant_all logbinopimplies tzero record.20.v6
  binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.20.v7 record.20.v8 ax-1 record.20.v0 logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop
  record.20.v1 quant_all record.20.v2 quant_all record.20.v3 quant_all record.20.v4 quant_all record.20.v5 quant_all logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop wff_quant wff_quant wff_quant wff_quant
  wff_quant record.20.v1 logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop record.20.v2 quant_all record.20.v3 quant_all record.20.v4 quant_all record.20.v5 quant_all logbinopimplies tzero record.20.v6 binpred_less_than wff_atom
  record.20.v6 wff_positive wff_logbinop wff_quant wff_quant wff_quant wff_quant record.20.v2 logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop record.20.v3 quant_all record.20.v4 quant_all record.20.v5 quant_all logbinopimplies
  tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop wff_quant wff_quant wff_quant record.20.v3 logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop record.20.v4 quant_all record.20.v5 quant_all
  logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop wff_quant wff_quant record.20.v4 logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop record.20.v5 quant_all logbinopimplies tzero
  record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop wff_quant record.20.v5 logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7 wff_logbinop logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive
  wff_logbinop logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop logbinopimplies logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop logbinopimplies logbinopimplies record.20.v7 record.20.v8
  wff_logbinop record.20.v7 wff_logbinop wff_logbinop logbinopiff tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop record.20.v6 df-positive
  record.20.v6 wff_positive tzero record.20.v6 binpred_less_than wff_atom bi1 ax-mp logbinopimplies tzero record.20.v6 binpred_less_than wff_atom record.20.v6 wff_positive wff_logbinop logbinopimplies logbinopimplies record.20.v7 record.20.v8 wff_logbinop record.20.v7
  wff_logbinop ax-1 ax-mp alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.21.v0 $f QUANT v33v0 $.
record.21.v1 $f var v33v1 $.
record.21.v2 $f wff v33v2 $.
record.21.v3 $f wff v33v3 $.
record.21.v4 $f var v33v4 $.
record.21.v5 $f wff v33v5 $.
record.21.v6 $f var v33v6 $.
record.21.v7 $f wff v33v7 $.
record.21.v8 $f wff v33v8 $.
record.21.v9 $f wff v33v9 $.
$d v33v9 v33v6 $.
$d v33v9 v33v4 $.
$d v33v9 v33v1 $.
$d v33v8 v33v6 $.
$d v33v8 v33v4 $.
$d v33v8 v33v1 $.
$d v33v7 v33v4 $.
$d v33v7 v33v1 $.
$d v33v6 v33v4 $.
$d v33v6 v33v1 $.
$d v33v5 v33v1 $.
$d v33v4 v33v1 $.
record.21.h0 $e |- implies forall v33v4 implies v33v5 forall v33v6 implies v33v7 implies implies implies v33v8 v33v9 iff v33v9 v33v8 iff iff v33v9 v33v8 implies v33v8 v33v9 iff v33v2 v33v3 $.
record.21 $p |- iff v33v0 v33v1 v33v2 v33v0 v33v1 v33v3 $=
  record.21.v4 quant_all logbinopimplies record.21.v6 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop
  logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7 wff_logbinop wff_quant record.21.v5 wff_logbinop wff_quant logbinopiff record.21.v1 record.21.v0 record.21.v3 wff_quant record.21.v1 record.21.v0 record.21.v2 wff_quant wff_logbinop
  record.21.v6 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8
  wff_logbinop wff_logbinop wff_logbinop record.21.v7 wff_logbinop wff_quant record.21.v4 quant_all logbinopimplies record.21.v6 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop
  wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7 wff_logbinop wff_quant record.21.v5 wff_logbinop wff_quant logbinopimplies logbinopiff logbinopimplies record.21.v9
  record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v6 quant_all logbinopimplies logbinopimplies
  logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7
  wff_logbinop wff_quant logbinopimplies logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop
  wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v9 record.21.v8 bi2 logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8
  wff_logbinop bi3 ax-mp record.21.v6 logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9
  record.21.v8 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies
  record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7 wff_logbinop logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9
  wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7 ax-1 alpha_2 ax-mp record.21.v4 record.21.v6 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff
  record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7 wff_logbinop wff_quant logbinopimplies record.21.v6 quant_all logbinopimplies
  logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop
  record.21.v7 wff_logbinop wff_quant record.21.v5 wff_logbinop record.21.v6 quant_all logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8
  record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop wff_logbinop record.21.v7 wff_logbinop wff_quant record.21.v5 ax-1 alpha_2 ax-mp record.21.v1 record.21.v0 record.21.v4 quant_all logbinopimplies record.21.v6 quant_all
  logbinopimplies logbinopimplies logbinopiff logbinopimplies record.21.v9 record.21.v8 wff_logbinop logbinopiff record.21.v8 record.21.v9 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.21.v8 record.21.v9 wff_logbinop logbinopimplies record.21.v9 record.21.v8 wff_logbinop wff_logbinop
  wff_logbinop record.21.v7 wff_logbinop wff_quant record.21.v5 wff_logbinop wff_quant record.21.v2 record.21.v3 record.21.h0 alpha_1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.22.v0 $f var v33v0 $.
record.22.v1 $f var v33v1 $.
record.22.v2 $f var v33v2 $.
record.22.v3 $f QUANT v33v3 $.
record.22.v4 $f var v33v4 $.
record.22.v5 $f QUANT v33v5 $.
record.22.v6 $f var v33v6 $.
record.22.v7 $f term v33v7 $.
record.22.v8 $f term v33v8 $.
record.22.v9 $f term v33v9 $.
record.22.v10 $f term v33v10 $.
record.22.v11 $f wff v33v11 $.
record.22.v12 $f wff v33v12 $.
$d v33v6 v33v11 $.
$d v33v6 v33v12 $.
$d v33v4 v33v11 $.
$d v33v4 v33v12 $.
$d v33v2 v33v11 $.
$d v33v2 v33v12 $.
$d v33v1 v33v11 $.
$d v33v1 v33v12 $.
$d v33v0 v33v11 $.
$d v33v0 v33v12 $.
record.22 $p |- forall v33v0 forall v33v1 forall v33v2 iff v33v3 v33v4 v33v5 v33v6 intle v33v7 v33v8 v33v9 v33v10 v33v3 v33v4 v33v5 v33v6 le + v33v7 v33v10 + v33v9 v33v8 $=
  logbinopimplies logbinopimplies record.22.v11 record.22.v12 wff_logbinop record.22.v11 wff_logbinop record.22.v0 quant_all record.22.v1 quant_all record.22.v2 quant_all logbinopiff record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v10 binop_plus tbinop
  record.22.v9 record.22.v8 binop_plus tbinop wff_le wff_quant wff_quant record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_quant wff_quant wff_logbinop wff_quant wff_quant wff_quant
  record.22.v11 record.22.v12 ax-1 record.22.v0 logbinopimplies logbinopimplies record.22.v11 record.22.v12 wff_logbinop record.22.v11 wff_logbinop record.22.v1 quant_all record.22.v2 quant_all logbinopiff record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v10
  binop_plus tbinop record.22.v9 record.22.v8 binop_plus tbinop wff_le wff_quant wff_quant record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_quant wff_quant wff_logbinop wff_quant
  wff_quant record.22.v1 logbinopimplies logbinopimplies record.22.v11 record.22.v12 wff_logbinop record.22.v11 wff_logbinop record.22.v2 quant_all logbinopiff record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v10 binop_plus tbinop record.22.v9 record.22.v8
  binop_plus tbinop wff_le wff_quant wff_quant record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_quant wff_quant wff_logbinop wff_quant record.22.v2 logbinopimplies logbinopimplies record.22.v11
  record.22.v12 wff_logbinop record.22.v11 wff_logbinop logbinopiff record.22.v4 record.22.v3 record.22.v6 record.22.v5 record.22.v7 record.22.v10 binop_plus tbinop record.22.v9 record.22.v8 binop_plus tbinop wff_le wff_quant wff_quant record.22.v4 record.22.v3
  record.22.v6 record.22.v5 record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_quant wff_quant wff_logbinop record.22.v4 record.22.v3 logbinopimplies logbinopimplies record.22.v11 record.22.v12 wff_logbinop record.22.v11 wff_logbinop record.22.v6 record.22.v5 record.22.v7
  record.22.v8 record.22.v9 record.22.v10 wff_intle wff_quant record.22.v6 record.22.v5 record.22.v7 record.22.v10 binop_plus tbinop record.22.v9 record.22.v8 binop_plus tbinop wff_le wff_quant record.22.v6 record.22.v5 logbinopimplies logbinopimplies record.22.v11
  record.22.v12 wff_logbinop record.22.v11 wff_logbinop record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle record.22.v7 record.22.v10 binop_plus tbinop record.22.v9 record.22.v8 binop_plus tbinop wff_le logbinopiff record.22.v7 record.22.v10 binop_plus
  tbinop record.22.v9 record.22.v8 binop_plus tbinop wff_le record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_logbinop logbinopimplies logbinopiff record.22.v7 record.22.v10 binop_plus tbinop record.22.v9 record.22.v8 binop_plus tbinop
  wff_le record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_logbinop logbinopimplies logbinopimplies record.22.v11 record.22.v12 wff_logbinop record.22.v11 wff_logbinop wff_logbinop record.22.v7 record.22.v8 record.22.v9 record.22.v10 df-intle logbinopiff record.22.v7
  record.22.v10 binop_plus tbinop record.22.v9 record.22.v8 binop_plus tbinop wff_le record.22.v7 record.22.v8 record.22.v9 record.22.v10 wff_intle wff_logbinop logbinopimplies logbinopimplies record.22.v11 record.22.v12 wff_logbinop record.22.v11 wff_logbinop ax-1
  ax-mp alpha_1 alpha_1 alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.23.v0 $f wff v33v0 $.
record.23.v1 $f wff v33v1 $.
record.23.v2 $f wff v33v2 $.
record.23.v3 $f QUANT v33v3 $.
record.23.v4 $f var v33v4 $.
record.23.v5 $f wff v33v5 $.
record.23.v6 $f wff v33v6 $.
record.23.v7 $f var v33v7 $.
record.23.v8 $f term v33v8 $.
record.23.v9 $f term v33v9 $.
record.23.v10 $f term v33v10 $.
$d v33v10 v33v4 $.
$d v33v9 v33v4 $.
$d v33v8 v33v4 $.
$d v33v7 v33v1 $.
record.23.h0 $e |- implies v33v1 v33v2 $.
record.23.h1 $e |- implies iff v33v3 v33v4 v33v5 v33v3 v33v4 v33v6 implies forall v33v7 v33v2 v33v1 $.
record.23.h2 $e |- implies iff forall v33v7 v33v2 v33v1 v33v0 $.
record.23.h3 $e |- implies iff sqrtupper v33v8 v33v9 v33v10 and positive v33v10 < * v33v8 * v33v10 v33v10 * v33v9 v33v9 iff v33v5 v33v6 $.
record.23 $p |- v33v0 $=
  logbinopiff record.23.v1 record.23.v7 quant_all record.23.v2 wff_quant wff_logbinop record.23.v0 logbinopimplies record.23.v7 quant_all record.23.v2 wff_quant record.23.v1 wff_logbinop logbinopiff record.23.v1 record.23.v7 quant_all record.23.v2 wff_quant wff_logbinop
  record.23.v7 record.23.v1 record.23.v2 record.23.h0 alpha_2 logbinopimplies record.23.v1 record.23.v7 quant_all record.23.v2 wff_quant wff_logbinop logbinopimplies logbinopiff record.23.v1 record.23.v7 quant_all record.23.v2 wff_quant wff_logbinop logbinopimplies record.23.v7
  quant_all record.23.v2 wff_quant record.23.v1 wff_logbinop wff_logbinop logbinopiff record.23.v4 record.23.v3 record.23.v6 wff_quant record.23.v4 record.23.v3 record.23.v5 wff_quant wff_logbinop logbinopimplies record.23.v1 record.23.v7 quant_all record.23.v2 wff_quant
  wff_logbinop logbinopiff logbinopand record.23.v8 record.23.v10 record.23.v10 binop_times tbinop binop_times tbinop record.23.v9 record.23.v9 binop_times tbinop binpred_less_than wff_atom record.23.v10 wff_positive wff_logbinop record.23.v8 record.23.v9 record.23.v10
  wff_sqrtupper wff_logbinop logbinopiff record.23.v4 record.23.v3 record.23.v6 wff_quant record.23.v4 record.23.v3 record.23.v5 wff_quant wff_logbinop record.23.v8 record.23.v9 record.23.v10 df-sqrtupper record.23.v4 record.23.v3 logbinopiff logbinopand record.23.v8 record.23.v10
  record.23.v10 binop_times tbinop binop_times tbinop record.23.v9 record.23.v9 binop_times tbinop binpred_less_than wff_atom record.23.v10 wff_positive wff_logbinop record.23.v8 record.23.v9 record.23.v10 wff_sqrtupper wff_logbinop record.23.v5 record.23.v6 record.23.h3
  alpha_1 ax-mp record.23.h1 ax-mp record.23.v7 quant_all record.23.v2 wff_quant record.23.v1 bi3 ax-mp ax-mp record.23.h2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.24.v0 $f QUANT v33v0 $.
record.24.v1 $f var v33v1 $.
record.24.v2 $f QUANT v33v2 $.
record.24.v3 $f var v33v3 $.
record.24.v4 $f QUANT v33v4 $.
record.24.v5 $f var v33v5 $.
record.24.v6 $f QUANT v33v6 $.
record.24.v7 $f var v33v7 $.
record.24.v8 $f wff v33v8 $.
record.24.v9 $f wff v33v9 $.
$d v33v9 v33v7 $.
$d v33v9 v33v5 $.
$d v33v9 v33v3 $.
$d v33v9 v33v1 $.
$d v33v8 v33v7 $.
$d v33v8 v33v5 $.
$d v33v8 v33v3 $.
$d v33v8 v33v1 $.
record.24 $p |- iff v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 implies implies v33v8 v33v9 iff v33v8 v33v9 v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 iff iff v33v8 v33v9 implies v33v8 v33v9 $=
  logbinopimplies logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_logbinop
  logbinopiff record.24.v1 record.24.v0 record.24.v3 record.24.v2 record.24.v5 record.24.v4 record.24.v7 record.24.v6 logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_quant wff_quant wff_quant
  wff_quant record.24.v1 record.24.v0 record.24.v3 record.24.v2 record.24.v5 record.24.v4 record.24.v7 record.24.v6 logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_quant wff_quant wff_quant
  wff_quant wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop bi2 record.24.v1 record.24.v0 logbinopimplies logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8
  wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_logbinop record.24.v3 record.24.v2 record.24.v5 record.24.v4 record.24.v7 record.24.v6 logbinopimplies logbinopiff record.24.v9
  record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.24.v3 record.24.v2 record.24.v5 record.24.v4 record.24.v7 record.24.v6 logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff
  record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.24.v3 record.24.v2 logbinopimplies logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies
  record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_logbinop record.24.v5 record.24.v4 record.24.v7 record.24.v6 logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop
  wff_logbinop wff_quant wff_quant record.24.v5 record.24.v4 record.24.v7 record.24.v6 logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_quant wff_quant record.24.v5 record.24.v4 logbinopimplies
  logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_logbinop record.24.v7
  record.24.v6 logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_quant record.24.v7 record.24.v6 logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8
  wff_logbinop wff_logbinop wff_quant record.24.v7 record.24.v6 logbinopimplies logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff
  record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9
  record.24.v8 wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8
  wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9
  record.24.v8 wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9
  record.24.v8 wff_logbinop wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff
  record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop wff_logbinop record.24.v8 record.24.v9 bi1 logbinopiff record.24.v9 record.24.v8 wff_logbinop
  logbinopimplies record.24.v9 record.24.v8 wff_logbinop bi3 ax-mp logbinopimplies logbinopiff record.24.v9 record.24.v8 wff_logbinop logbinopimplies record.24.v9 record.24.v8 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.24.v9 record.24.v8 wff_logbinop logbinopiff
  record.24.v9 record.24.v8 wff_logbinop wff_logbinop bi3 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.25.v0 $f wff v33v0 $.
record.25.v1 $f wff v33v1 $.
record.25.v2 $f wff v33v2 $.
record.25.v3 $f QUANT v33v3 $.
record.25.v4 $f var v33v4 $.
record.25.v5 $f wff v33v5 $.
record.25.v6 $f wff v33v6 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
record.25.h0 $e |- implies implies implies iff v33v5 v33v6 v33v6 implies iff v33v5 v33v6 v33v5 implies iff v33v0 iff v33v1 v33v2 v33v0 $.
record.25 $p |- implies iff v33v0 iff v33v1 v33v2 iff v33v3 v33v4 v33v1 v33v3 v33v4 v33v2 $=
  record.25.v4 record.25.v3 logbinopiff logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop record.25.v1 record.25.v2 logbinopimplies record.25.v0 logbinopiff logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop wff_logbinop logbinopimplies
  logbinopiff record.25.v2 record.25.v1 wff_logbinop logbinopiff logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.25.v5 logbinopiff record.25.v6 record.25.v5 wff_logbinop wff_logbinop logbinopimplies record.25.v6
  logbinopiff record.25.v6 record.25.v5 wff_logbinop wff_logbinop wff_logbinop logbinopimplies record.25.v0 logbinopiff logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.25.v5 record.25.v6 wff_logbinop logbinopiff
  record.25.v6 record.25.v5 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.25.v5 logbinopiff record.25.v6 record.25.v5 wff_logbinop wff_logbinop logbinopimplies record.25.v6 logbinopiff record.25.v6 record.25.v5 wff_logbinop wff_logbinop wff_logbinop record.25.v5 record.25.v6
  bi2 logbinopiff record.25.v6 record.25.v5 wff_logbinop record.25.v6 record.25.v5 ax-2 ax-mp record.25.h0 ax-mp logbinopimplies logbinopimplies logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop logbinopiff logbinopiff record.25.v2
  record.25.v1 wff_logbinop record.25.v0 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopiff record.25.v2 record.25.v1 wff_logbinop logbinopiff logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop wff_logbinop logbinopimplies record.25.v0 logbinopiff
  logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop wff_logbinop wff_logbinop record.25.v0 logbinopiff record.25.v2 record.25.v1 wff_logbinop bi1 logbinopiff logbinopiff record.25.v2 record.25.v1 wff_logbinop record.25.v0 wff_logbinop record.25.v0
  logbinopiff record.25.v2 record.25.v1 wff_logbinop ax-2 ax-mp ax-mp alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.26.v0 $f wff v33v0 $.
record.26.v1 $f QUANT v33v1 $.
record.26.v2 $f var v33v2 $.
record.26.v3 $f wff v33v3 $.
record.26.v4 $f wff v33v4 $.
record.26.v5 $f wff v33v5 $.
record.26.v6 $f var v33v6 $.
record.26.v7 $f term v33v7 $.
record.26.v8 $f term v33v8 $.
record.26.v9 $f term v33v9 $.
record.26.v10 $f term v33v10 $.
record.26.v11 $f wff v33v11 $.
record.26.v12 $f wff v33v12 $.
$d v33v10 v33v6 $.
$d v33v9 v33v6 $.
$d v33v8 v33v6 $.
$d v33v7 v33v6 $.
$d v33v2 v33v0 $.
record.26.h0 $e |- implies implies v33v5 forall v33v6 implies le + v33v7 v33v8 + v33v9 v33v10 intle v33v7 v33v10 v33v9 v33v8 implies implies implies not v33v11 not v33v12 implies v33v12 v33v11 implies v33v0 iff v33v3 v33v4 $.
record.26 $p |- implies v33v0 iff v33v1 v33v2 v33v3 v33v1 v33v2 v33v4 $=
  record.26.v2 record.26.v1 record.26.v0 record.26.v3 record.26.v4 logbinopimplies logbinopimplies record.26.v11 record.26.v12 wff_logbinop logbinopimplies record.26.v12 wff_not record.26.v11 wff_not wff_logbinop wff_logbinop logbinopimplies logbinopiff record.26.v4 record.26.v3 wff_logbinop
  record.26.v0 wff_logbinop record.26.v11 record.26.v12 ax-3 logbinopimplies record.26.v6 quant_all logbinopimplies record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop
  wff_le wff_logbinop wff_quant record.26.v5 wff_logbinop logbinopimplies logbinopimplies logbinopiff record.26.v4 record.26.v3 wff_logbinop record.26.v0 wff_logbinop logbinopimplies logbinopimplies record.26.v11 record.26.v12 wff_logbinop logbinopimplies record.26.v12 wff_not record.26.v11
  wff_not wff_logbinop wff_logbinop wff_logbinop record.26.v6 quant_all logbinopimplies record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le wff_logbinop
  wff_quant logbinopimplies record.26.v6 quant_all logbinopimplies record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le wff_logbinop wff_quant record.26.v5
  wff_logbinop logbinopiff record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle wff_logbinop record.26.v6 quant_all logbinopimplies record.26.v7 record.26.v10
  record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le wff_logbinop wff_quant record.26.v7 record.26.v10 record.26.v9 record.26.v8 df-intle record.26.v6 logbinopiff record.26.v7
  record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle wff_logbinop logbinopimplies record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8
  binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le wff_logbinop record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le
  bi2 alpha_2 ax-mp record.26.v6 quant_all logbinopimplies record.26.v7 record.26.v10 record.26.v9 record.26.v8 wff_intle record.26.v7 record.26.v8 binop_plus tbinop record.26.v9 record.26.v10 binop_plus tbinop wff_le wff_logbinop wff_quant
  record.26.v5 ax-1 ax-mp record.26.h0 ax-mp ax-mp alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.27.v0 $f QUANT v33v0 $.
record.27.v1 $f var v33v1 $.
record.27.v2 $f QUANT v33v2 $.
record.27.v3 $f var v33v3 $.
record.27.v4 $f QUANT v33v4 $.
record.27.v5 $f var v33v5 $.
record.27.v6 $f QUANT v33v6 $.
record.27.v7 $f var v33v7 $.
record.27.v8 $f wff v33v8 $.
record.27.v9 $f var v33v9 $.
record.27.v10 $f wff v33v10 $.
record.27.v11 $f wff v33v11 $.
record.27.v12 $f wff v33v12 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v9 v33v5 $.
$d v33v9 v33v4 $.
$d v33v9 v33v3 $.
$d v33v9 v33v2 $.
$d v33v9 v33v1 $.
$d v33v9 v33v0 $.
$d v33v7 v33v11 $.
$d v33v7 v33v12 $.
$d v33v5 v33v11 $.
$d v33v5 v33v12 $.
$d v33v3 v33v11 $.
$d v33v3 v33v12 $.
$d v33v1 v33v11 $.
$d v33v1 v33v12 $.
record.27.h0 $e |- iff v33v8 v33v10 $.
record.27 $p |- implies v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 forall v33v9 v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v10 $=
  record.27.v9 record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant wff_quant wff_quant record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6
  record.27.v10 wff_quant wff_quant wff_quant wff_quant logbinopiff record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v10 wff_quant wff_quant wff_quant wff_quant record.27.v1 record.27.v0 record.27.v3
  record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant wff_quant wff_quant wff_logbinop logbinopimplies record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v10 wff_quant
  wff_quant wff_quant wff_quant record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant wff_quant wff_quant wff_logbinop logbinopimplies logbinopimplies record.27.v11 record.27.v12 wff_logbinop
  record.27.v11 wff_logbinop logbinopiff record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v10 wff_quant wff_quant wff_quant wff_quant record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4
  record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant wff_quant wff_quant wff_logbinop record.27.v11 record.27.v12 ax-1 record.27.v1 record.27.v0 logbinopimplies logbinopimplies record.27.v11 record.27.v12 wff_logbinop record.27.v11 wff_logbinop record.27.v3 record.27.v2
  record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant wff_quant record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v10 wff_quant wff_quant wff_quant record.27.v3 record.27.v2 logbinopimplies logbinopimplies
  record.27.v11 record.27.v12 wff_logbinop record.27.v11 wff_logbinop record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v10 wff_quant wff_quant record.27.v5 record.27.v4 logbinopimplies
  logbinopimplies record.27.v11 record.27.v12 wff_logbinop record.27.v11 wff_logbinop record.27.v7 record.27.v6 record.27.v8 wff_quant record.27.v7 record.27.v6 record.27.v10 wff_quant record.27.v7 record.27.v6 logbinopimplies logbinopimplies record.27.v11 record.27.v12 wff_logbinop record.27.v11
  wff_logbinop record.27.v8 record.27.v10 logbinopiff record.27.v10 record.27.v8 wff_logbinop logbinopimplies logbinopiff record.27.v10 record.27.v8 wff_logbinop logbinopimplies logbinopimplies record.27.v11 record.27.v12 wff_logbinop record.27.v11 wff_logbinop wff_logbinop record.27.h0 logbinopiff
  record.27.v10 record.27.v8 wff_logbinop logbinopimplies logbinopimplies record.27.v11 record.27.v12 wff_logbinop record.27.v11 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 ax-mp record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5
  record.27.v4 record.27.v7 record.27.v6 record.27.v8 wff_quant wff_quant wff_quant wff_quant record.27.v1 record.27.v0 record.27.v3 record.27.v2 record.27.v5 record.27.v4 record.27.v7 record.27.v6 record.27.v10 wff_quant wff_quant wff_quant wff_quant bi1
  ax-mp alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 v33v18 v33v19 v33v20 $.
record.28.v0 $f QUANT v33v0 $.
record.28.v1 $f var v33v1 $.
record.28.v2 $f QUANT v33v2 $.
record.28.v3 $f var v33v3 $.
record.28.v4 $f QUANT v33v4 $.
record.28.v5 $f var v33v5 $.
record.28.v6 $f QUANT v33v6 $.
record.28.v7 $f var v33v7 $.
record.28.v8 $f QUANT v33v8 $.
record.28.v9 $f var v33v9 $.
record.28.v10 $f QUANT v33v10 $.
record.28.v11 $f var v33v11 $.
record.28.v12 $f QUANT v33v12 $.
record.28.v13 $f var v33v13 $.
record.28.v14 $f term v33v14 $.
record.28.v15 $f term v33v15 $.
record.28.v16 $f term v33v16 $.
record.28.v17 $f term v33v17 $.
record.28.v18 $f term v33v18 $.
record.28.v19 $f wff v33v19 $.
record.28.v20 $f wff v33v20 $.
$d v33v13 v33v19 $.
$d v33v13 v33v20 $.
$d v33v11 v33v19 $.
$d v33v11 v33v20 $.
$d v33v9 v33v19 $.
$d v33v9 v33v20 $.
$d v33v7 v33v19 $.
$d v33v7 v33v20 $.
$d v33v5 v33v19 $.
$d v33v5 v33v20 $.
$d v33v3 v33v19 $.
$d v33v3 v33v20 $.
$d v33v1 v33v19 $.
$d v33v1 v33v20 $.
record.28 $p |- iff v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 sqrtinterval v33v14 v33v15 v33v16 v33v17 v33v18 v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 and sqrtlower v33v14 v33v15 v33v16 sqrtupper v33v14 v33v17 v33v18 $=
  logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop logbinopiff record.28.v1 record.28.v0 record.28.v3 record.28.v2 record.28.v5 record.28.v4 record.28.v7 record.28.v6 record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12
  logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.28.v1 record.28.v0 record.28.v3 record.28.v2 record.28.v5
  record.28.v4 record.28.v7 record.28.v6 record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant
  wff_logbinop record.28.v19 record.28.v20 ax-1 record.28.v1 record.28.v0 logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop record.28.v3 record.28.v2 record.28.v5 record.28.v4 record.28.v7 record.28.v6 record.28.v9 record.28.v8 record.28.v11
  record.28.v10 record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.28.v3 record.28.v2 record.28.v5 record.28.v4 record.28.v7 record.28.v6 record.28.v9
  record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12 logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.28.v3
  record.28.v2 logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop record.28.v5 record.28.v4 record.28.v7 record.28.v6 record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17
  record.28.v18 wff_sqrtinterval wff_quant wff_quant wff_quant wff_quant wff_quant record.28.v5 record.28.v4 record.28.v7 record.28.v6 record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12 logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper
  record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant record.28.v5 record.28.v4 logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop record.28.v7 record.28.v6 record.28.v9
  record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_quant wff_quant wff_quant wff_quant record.28.v7 record.28.v6 record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13
  record.28.v12 logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant wff_quant wff_quant wff_quant record.28.v7 record.28.v6 logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop
  record.28.v19 wff_logbinop record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_quant wff_quant wff_quant record.28.v9 record.28.v8 record.28.v11 record.28.v10 record.28.v13
  record.28.v12 logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant wff_quant wff_quant record.28.v9 record.28.v8 logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19
  wff_logbinop record.28.v11 record.28.v10 record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_quant wff_quant record.28.v11 record.28.v10 record.28.v13 record.28.v12 logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper
  record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant wff_quant record.28.v11 record.28.v10 logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop record.28.v13 record.28.v12 record.28.v14 record.28.v15 record.28.v16 record.28.v17
  record.28.v18 wff_sqrtinterval wff_quant record.28.v13 record.28.v12 logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop wff_quant record.28.v13 record.28.v12 logbinopimplies logbinopimplies record.28.v19 record.28.v20
  wff_logbinop record.28.v19 wff_logbinop record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop logbinopiff logbinopand record.28.v14
  record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_logbinop logbinopimplies logbinopiff logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper
  record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_logbinop logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop wff_logbinop record.28.v14 record.28.v15
  record.28.v16 record.28.v17 record.28.v18 df-sqrtinterval logbinopiff logbinopand record.28.v14 record.28.v17 record.28.v18 wff_sqrtupper record.28.v14 record.28.v15 record.28.v16 wff_sqrtlower wff_logbinop record.28.v14 record.28.v15 record.28.v16 record.28.v17 record.28.v18 wff_sqrtinterval wff_logbinop
  logbinopimplies logbinopimplies record.28.v19 record.28.v20 wff_logbinop record.28.v19 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 alpha_1 alpha_1 alpha_1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.29.v0 $f var v33v0 $.
record.29.v1 $f var v33v1 $.
record.29.v2 $f var v33v2 $.
record.29.v3 $f var v33v3 $.
record.29.v4 $f var v33v4 $.
record.29.v5 $f var v33v5 $.
record.29.v6 $f var v33v6 $.
record.29.v7 $f wff v33v7 $.
record.29.v8 $f wff v33v8 $.
record.29.v9 $f var v33v9 $.
record.29.v10 $f wff v33v10 $.
record.29.v11 $f wff v33v11 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v9 v33v5 $.
$d v33v9 v33v4 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v8 v33v4 $.
$d v33v3 v33v10 $.
$d v33v3 v33v11 $.
$d v33v2 v33v10 $.
$d v33v2 v33v11 $.
$d v33v1 v33v10 $.
$d v33v1 v33v11 $.
$d v33v0 v33v10 $.
$d v33v0 v33v11 $.
record.29.h0 $e |- implies v33v8 v33v7 $.
record.29 $p |- forall v33v0 forall v33v1 forall v33v2 forall v33v3 implies implies forall v33v4 forall v33v5 forall v33v6 v33v7 v33v8 forall v33v9 iff v33v8 forall v33v4 forall v33v5 forall v33v6 v33v7 $=
  logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop record.29.v0 quant_all record.29.v1 quant_all record.29.v2 quant_all record.29.v3 quant_all logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4 quant_all record.29.v5
  quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop wff_quant logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant
  wff_logbinop wff_logbinop wff_quant wff_quant wff_quant wff_quant record.29.v10 record.29.v11 ax-1 record.29.v0 logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop record.29.v1 quant_all record.29.v2 quant_all record.29.v3
  quant_all logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop wff_quant logbinopimplies record.29.v8 record.29.v4 quant_all
  record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop wff_quant wff_quant wff_quant record.29.v1 logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop record.29.v2
  quant_all record.29.v3 quant_all logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop wff_quant logbinopimplies record.29.v8
  record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop wff_quant wff_quant record.29.v2 logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop
  record.29.v3 quant_all logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop wff_quant logbinopimplies record.29.v8 record.29.v4
  quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop wff_quant record.29.v3 logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop logbinopimplies record.29.v9
  quant_all logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop wff_quant logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6
  quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8
  wff_logbinop wff_quant logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4
  quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop wff_quant logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant
  wff_quant wff_quant wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop wff_logbinop record.29.v9 logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7
  wff_quant wff_quant wff_quant wff_logbinop logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop logbinopimplies record.29.v4 quant_all record.29.v5 quant_all
  record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop logbinopimplies logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop
  logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop record.29.v4 record.29.v8 record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant
  wff_quant record.29.v5 record.29.v8 record.29.v6 quant_all record.29.v7 wff_quant record.29.v6 record.29.v8 record.29.v7 record.29.h0 alpha_2 alpha_2 alpha_2 record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7
  wff_quant wff_quant wff_quant bi3 ax-mp alpha_2 logbinopimplies record.29.v9 quant_all logbinopiff record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant record.29.v8 wff_logbinop
  wff_quant logbinopimplies record.29.v8 record.29.v4 quant_all record.29.v5 quant_all record.29.v6 quant_all record.29.v7 wff_quant wff_quant wff_quant wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.29.v10 record.29.v11 wff_logbinop record.29.v10 wff_logbinop
  ax-1 ax-mp alpha_2 alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.30.v0 $f var v33v0 $.
record.30.v1 $f QUANT v33v1 $.
record.30.v2 $f var v33v2 $.
record.30.v3 $f var v33v3 $.
record.30.v4 $f wff v33v4 $.
record.30.v5 $f wff v33v5 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
$d v33v5 v33v0 $.
$d v33v4 v33v2 $.
$d v33v4 v33v0 $.
$d v33v3 v33v2 $.
$d v33v3 v33v0 $.
record.30.h0 $e |- v33v4 $.
record.30.h1 $e |- implies iff v33v5 forall v33v3 v33v4 implies forall v33v3 v33v4 v33v5 $.
record.30 $p |- forall v33v0 iff v33v1 v33v2 implies forall v33v3 v33v4 v33v5 v33v1 v33v2 iff v33v5 forall v33v3 v33v4 $=
  logbinopimplies logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop logbinopiff record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop wff_logbinop record.30.v0 quant_all logbinopiff record.30.v2 record.30.v1 logbinopiff
  record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop wff_quant record.30.v2 record.30.v1 logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop wff_quant wff_logbinop wff_quant record.30.h1 record.30.v0 logbinopimplies
  logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop logbinopiff record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop wff_logbinop logbinopiff record.30.v2 record.30.v1 logbinopiff record.30.v3 quant_all record.30.v4
  wff_quant record.30.v5 wff_logbinop wff_quant record.30.v2 record.30.v1 logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop wff_quant wff_logbinop record.30.v2 record.30.v1 logbinopimplies logbinopimplies record.30.v5 record.30.v3 quant_all
  record.30.v4 wff_quant wff_logbinop logbinopiff record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop wff_logbinop logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop logbinopiff record.30.v3 quant_all record.30.v4
  wff_quant record.30.v5 wff_logbinop logbinopimplies logbinopiff record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopiff
  record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop
  logbinopiff record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop wff_logbinop wff_logbinop logbinopimplies record.30.v3 quant_all record.30.v4 wff_quant record.30.v5 wff_logbinop logbinopimplies logbinopiff record.30.v3 quant_all record.30.v4 wff_quant
  record.30.v5 wff_logbinop logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop wff_logbinop record.30.v3 record.30.v5 record.30.v4 record.30.v4 logbinopimplies record.30.v4 record.30.v5 wff_logbinop record.30.h0 record.30.v4 record.30.v5 ax-1
  ax-mp alpha_2 record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant bi3 ax-mp logbinopimplies record.30.v5 record.30.v3 quant_all record.30.v4 wff_quant wff_logbinop logbinopiff record.30.v3 quant_all record.30.v4 wff_quant record.30.v5
  wff_logbinop bi3 ax-mp alpha_1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 v33v18 $.
record.31.v0 $f wff v33v0 $.
record.31.v1 $f QUANT v33v1 $.
record.31.v2 $f var v33v2 $.
record.31.v3 $f wff v33v3 $.
record.31.v4 $f wff v33v4 $.
record.31.v5 $f var v33v5 $.
record.31.v6 $f var v33v6 $.
record.31.v7 $f var v33v7 $.
record.31.v8 $f var v33v8 $.
record.31.v9 $f var v33v9 $.
record.31.v10 $f var v33v10 $.
record.31.v11 $f var v33v11 $.
record.31.v12 $f var v33v12 $.
record.31.v13 $f term v33v13 $.
record.31.v14 $f term v33v14 $.
record.31.v15 $f term v33v15 $.
record.31.v16 $f term v33v16 $.
record.31.v17 $f term v33v17 $.
record.31.v18 $f term v33v18 $.
$d v33v18 v33v12 $.
$d v33v18 v33v11 $.
$d v33v18 v33v10 $.
$d v33v18 v33v9 $.
$d v33v18 v33v8 $.
$d v33v18 v33v7 $.
$d v33v18 v33v6 $.
$d v33v18 v33v5 $.
$d v33v17 v33v12 $.
$d v33v17 v33v11 $.
$d v33v17 v33v10 $.
$d v33v17 v33v9 $.
$d v33v17 v33v8 $.
$d v33v17 v33v7 $.
$d v33v17 v33v6 $.
$d v33v17 v33v5 $.
$d v33v16 v33v12 $.
$d v33v16 v33v11 $.
$d v33v16 v33v10 $.
$d v33v16 v33v9 $.
$d v33v16 v33v8 $.
$d v33v16 v33v7 $.
$d v33v16 v33v6 $.
$d v33v16 v33v5 $.
$d v33v15 v33v12 $.
$d v33v15 v33v11 $.
$d v33v15 v33v10 $.
$d v33v15 v33v9 $.
$d v33v15 v33v8 $.
$d v33v15 v33v7 $.
$d v33v15 v33v6 $.
$d v33v15 v33v5 $.
$d v33v14 v33v12 $.
$d v33v14 v33v11 $.
$d v33v14 v33v10 $.
$d v33v14 v33v9 $.
$d v33v14 v33v8 $.
$d v33v14 v33v7 $.
$d v33v14 v33v6 $.
$d v33v14 v33v5 $.
$d v33v13 v33v12 $.
$d v33v13 v33v11 $.
$d v33v13 v33v10 $.
$d v33v13 v33v9 $.
$d v33v13 v33v8 $.
$d v33v13 v33v7 $.
$d v33v13 v33v6 $.
$d v33v13 v33v5 $.
$d v33v2 v33v0 $.
record.31.h0 $e |- implies forall v33v5 forall v33v6 forall v33v7 forall v33v8 forall v33v9 forall v33v10 forall v33v11 forall v33v12 implies qeq v33v13 v33v14 v33v15 v33v16 v33v17 v33v18 qneg v33v17 v33v16 v33v18 v33v13 v33v14 v33v15 implies v33v0 iff v33v3 v33v4 $.
record.31 $p |- implies v33v0 iff v33v1 v33v2 v33v3 v33v1 v33v2 v33v4 $=
  record.31.v2 record.31.v1 record.31.v0 record.31.v3 record.31.v4 record.31.v5 quant_all record.31.v6 quant_all record.31.v7 quant_all record.31.v8 quant_all record.31.v9 quant_all record.31.v10 quant_all record.31.v11 quant_all record.31.v12 quant_all logbinopimplies
  record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant
  wff_quant logbinopimplies logbinopiff record.31.v4 record.31.v3 wff_logbinop record.31.v0 wff_logbinop logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15
  wff_qneg wff_logbinop record.31.v5 quant_all record.31.v6 quant_all record.31.v7 quant_all record.31.v8 quant_all record.31.v9 quant_all record.31.v10 quant_all record.31.v11 quant_all record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18
  record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.31.v17 record.31.v16
  record.31.v18 record.31.v13 record.31.v14 record.31.v15 df-qneg record.31.v5 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop
  record.31.v6 quant_all record.31.v7 quant_all record.31.v8 quant_all record.31.v9 quant_all record.31.v10 quant_all record.31.v11 quant_all record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg
  record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant record.31.v6 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17
  record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop record.31.v7 quant_all record.31.v8 quant_all record.31.v9 quant_all record.31.v10 quant_all record.31.v11 quant_all record.31.v12 quant_all
  logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant wff_quant wff_quant wff_quant wff_quant wff_quant
  record.31.v7 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop record.31.v8 quant_all record.31.v9 quant_all record.31.v10
  quant_all record.31.v11 quant_all record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant
  wff_quant wff_quant wff_quant wff_quant record.31.v8 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop record.31.v9
  quant_all record.31.v10 quant_all record.31.v11 quant_all record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq
  wff_logbinop wff_quant wff_quant wff_quant wff_quant record.31.v9 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop
  record.31.v10 quant_all record.31.v11 quant_all record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop
  wff_quant wff_quant wff_quant record.31.v10 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop record.31.v11 quant_all
  record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant wff_quant record.31.v11 logbinopiff
  record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop record.31.v12 quant_all logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13
  record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq wff_logbinop wff_quant record.31.v12 logbinopiff record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq record.31.v17
  record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg wff_logbinop logbinopimplies record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq
  wff_logbinop record.31.v17 record.31.v16 record.31.v18 record.31.v13 record.31.v14 record.31.v15 wff_qneg record.31.v13 record.31.v14 record.31.v15 record.31.v16 record.31.v17 record.31.v18 wff_qeq bi2 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2 alpha_2
  alpha_2 alpha_2 ax-mp record.31.h0 ax-mp alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.32.v0 $f var v33v0 $.
record.32.v1 $f QUANT v33v1 $.
record.32.v2 $f var v33v2 $.
record.32.v3 $f QUANT v33v3 $.
record.32.v4 $f var v33v4 $.
record.32.v5 $f QUANT v33v5 $.
record.32.v6 $f var v33v6 $.
record.32.v7 $f term v33v7 $.
record.32.v8 $f term v33v8 $.
record.32.v9 $f term v33v9 $.
record.32.v10 $f term v33v10 $.
record.32.v11 $f var v33v11 $.
record.32.v12 $f var v33v12 $.
record.32.v13 $f wff v33v13 $.
record.32.v14 $f wff v33v14 $.
$d v33v12 v33v11 $.
$d v33v12 v33v10 $.
$d v33v12 v33v9 $.
$d v33v12 v33v8 $.
$d v33v12 v33v7 $.
$d v33v11 v33v10 $.
$d v33v11 v33v9 $.
$d v33v11 v33v8 $.
$d v33v11 v33v7 $.
$d v33v6 v33v13 $.
$d v33v6 v33v14 $.
$d v33v4 v33v13 $.
$d v33v4 v33v14 $.
$d v33v2 v33v13 $.
$d v33v2 v33v14 $.
$d v33v0 v33v13 $.
$d v33v0 v33v14 $.
record.32 $p |- forall v33v0 iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 nthrootupper v33v7 v33v8 v33v9 v33v10 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 and positive v33v8 and positive v33v10 exists v33v11 exists v33v12 and pow v33v9 v33v8 v33v11 and pow v33v10 v33v8 v33v12 < * v33v7 v33v12 v33v11 $=
  logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop record.32.v0 quant_all logbinopiff record.32.v2 record.32.v1 record.32.v4 record.32.v3 record.32.v6 record.32.v5 logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex
  logbinopand logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow
  wff_logbinop wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8 wff_positive wff_logbinop wff_quant wff_quant wff_quant record.32.v2 record.32.v1 record.32.v4 record.32.v3 record.32.v6 record.32.v5 record.32.v7 record.32.v8 record.32.v9 record.32.v10
  wff_nthrootupper wff_quant wff_quant wff_quant wff_logbinop wff_quant record.32.v13 record.32.v14 ax-1 record.32.v0 logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop logbinopiff record.32.v2 record.32.v1 record.32.v4 record.32.v3
  record.32.v6 record.32.v5 logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12
  tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8 wff_positive wff_logbinop wff_quant wff_quant wff_quant record.32.v2 record.32.v1
  record.32.v4 record.32.v3 record.32.v6 record.32.v5 record.32.v7 record.32.v8 record.32.v9 record.32.v10 wff_nthrootupper wff_quant wff_quant wff_quant wff_logbinop record.32.v2 record.32.v1 logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop
  record.32.v4 record.32.v3 record.32.v6 record.32.v5 record.32.v7 record.32.v8 record.32.v9 record.32.v10 wff_nthrootupper wff_quant wff_quant record.32.v4 record.32.v3 record.32.v6 record.32.v5 logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand
  logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop
  wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8 wff_positive wff_logbinop wff_quant wff_quant record.32.v4 record.32.v3 logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop record.32.v6 record.32.v5 record.32.v7
  record.32.v8 record.32.v9 record.32.v10 wff_nthrootupper wff_quant record.32.v6 record.32.v5 logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop record.32.v11 tvar
  binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8 wff_positive wff_logbinop
  wff_quant record.32.v6 record.32.v5 logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop record.32.v7 record.32.v8 record.32.v9 record.32.v10 wff_nthrootupper logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand
  logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop
  wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8 wff_positive wff_logbinop logbinopiff logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop
  record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8
  wff_positive wff_logbinop record.32.v7 record.32.v8 record.32.v9 record.32.v10 wff_nthrootupper wff_logbinop logbinopimplies logbinopiff logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand logbinopand record.32.v7 record.32.v12 tvar binop_times
  tbinop record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8 record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop wff_quant wff_quant record.32.v10 wff_positive wff_logbinop
  record.32.v8 wff_positive wff_logbinop record.32.v7 record.32.v8 record.32.v9 record.32.v10 wff_nthrootupper wff_logbinop logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop wff_logbinop record.32.v7 record.32.v8 record.32.v9 record.32.v10 record.32.v11
  record.32.v12 df-nthrootupper logbinopiff logbinopand logbinopand record.32.v11 quant_ex record.32.v12 quant_ex logbinopand logbinopand record.32.v7 record.32.v12 tvar binop_times tbinop record.32.v11 tvar binpred_less_than wff_atom record.32.v10 record.32.v8
  record.32.v12 tvar wff_pow wff_logbinop record.32.v9 record.32.v8 record.32.v11 tvar wff_pow wff_logbinop wff_quant wff_quant record.32.v10 wff_positive wff_logbinop record.32.v8 wff_positive wff_logbinop record.32.v7 record.32.v8 record.32.v9 record.32.v10
  wff_nthrootupper wff_logbinop logbinopimplies logbinopimplies record.32.v13 record.32.v14 wff_logbinop record.32.v13 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.33.v0 $f var v33v0 $.
record.33.v1 $f wff v33v1 $.
record.33.v2 $f wff v33v2 $.
record.33.v3 $f var v33v3 $.
record.33.v4 $f wff v33v4 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.33.h0 $e |- implies iff exists v33v3 v33v4 not forall v33v3 not v33v4 iff not v33v1 not v33v2 $.
record.33 $p |- forall v33v0 implies v33v1 v33v2 $=
  logbinopimplies record.33.v1 wff_not record.33.v2 wff_not wff_logbinop record.33.v0 quant_all logbinopimplies record.33.v2 record.33.v1 wff_logbinop wff_quant logbinopiff record.33.v2 wff_not record.33.v1 wff_not wff_logbinop logbinopimplies record.33.v1 wff_not
  record.33.v2 wff_not wff_logbinop logbinopiff record.33.v3 quant_all record.33.v4 wff_not wff_quant wff_not record.33.v3 quant_ex record.33.v4 wff_quant wff_logbinop logbinopiff record.33.v2 wff_not record.33.v1 wff_not wff_logbinop record.33.v3
  record.33.v4 exists_def record.33.h0 ax-mp record.33.v1 wff_not record.33.v2 wff_not bi2 ax-mp record.33.v0 logbinopimplies record.33.v1 wff_not record.33.v2 wff_not wff_logbinop logbinopimplies record.33.v2 record.33.v1 wff_logbinop record.33.v2
  record.33.v1 ax-3 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.34.v0 $f wff v33v0 $.
record.34.v1 $f var v33v1 $.
record.34.v2 $f var v33v2 $.
record.34.v3 $f term v33v3 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
record.34.h0 $e |- not forall v33v1 forall v33v2 implies < 0 v33v3 positive v33v3 $.
record.34 $p |- v33v0 $=
  record.34.v1 quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.34.v0 logbinopiff tzero record.34.v3 binpred_less_than wff_atom record.34.v3 wff_positive
  wff_logbinop record.34.v1 quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant record.34.v3 df-positive record.34.v1 logbinopiff tzero record.34.v3 binpred_less_than
  wff_atom record.34.v3 wff_positive wff_logbinop record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant record.34.v2 logbinopiff tzero record.34.v3 binpred_less_than wff_atom record.34.v3
  wff_positive wff_logbinop logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom bi2 alpha_2 alpha_2 ax-mp logbinopimplies record.34.v1
  quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant wff_not record.34.v0 wff_not wff_logbinop logbinopimplies record.34.v0 record.34.v1 quant_all record.34.v2
  quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant wff_logbinop record.34.v1 quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than
  wff_atom wff_logbinop wff_quant wff_quant wff_not logbinopimplies record.34.v1 quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant wff_not record.34.v0
  wff_not wff_logbinop record.34.h0 record.34.v1 quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant wff_not record.34.v0 wff_not ax-1 ax-mp
  record.34.v0 record.34.v1 quant_all record.34.v2 quant_all logbinopimplies record.34.v3 wff_positive tzero record.34.v3 binpred_less_than wff_atom wff_logbinop wff_quant wff_quant ax-3 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.35.v0 $f wff v33v0 $.
record.35.v1 $f QUANT v33v1 $.
record.35.v2 $f var v33v2 $.
record.35.v3 $f wff v33v3 $.
record.35.v4 $f wff v33v4 $.
record.35.v5 $f QUANT v33v5 $.
record.35.v6 $f var v33v6 $.
record.35.v7 $f term v33v7 $.
record.35.v8 $f term v33v8 $.
record.35.v9 $f term v33v9 $.
record.35.v10 $f wff v33v10 $.
record.35.v11 $f wff v33v11 $.
$d v33v6 v33v10 $.
$d v33v6 v33v11 $.
$d v33v2 v33v0 $.
record.35.h0 $e |- implies iff v33v5 v33v6 between v33v7 v33v8 v33v9 v33v5 v33v6 and le v33v7 v33v8 le v33v8 v33v9 implies v33v0 iff v33v3 v33v4 $.
record.35 $p |- implies v33v0 iff v33v1 v33v2 v33v3 v33v1 v33v2 v33v4 $=
  record.35.v2 record.35.v1 record.35.v0 record.35.v3 record.35.v4 logbinopiff record.35.v6 record.35.v5 logbinopand record.35.v8 record.35.v9 wff_le record.35.v7 record.35.v8 wff_le wff_logbinop wff_quant record.35.v6 record.35.v5 record.35.v7 record.35.v8 record.35.v9
  wff_between wff_quant wff_logbinop logbinopimplies logbinopiff record.35.v4 record.35.v3 wff_logbinop record.35.v0 wff_logbinop logbinopimplies logbinopimplies record.35.v10 record.35.v11 wff_logbinop record.35.v10 wff_logbinop logbinopiff record.35.v6 record.35.v5 logbinopand record.35.v8
  record.35.v9 wff_le record.35.v7 record.35.v8 wff_le wff_logbinop wff_quant record.35.v6 record.35.v5 record.35.v7 record.35.v8 record.35.v9 wff_between wff_quant wff_logbinop record.35.v10 record.35.v11 ax-1 record.35.v6 record.35.v5 logbinopimplies logbinopimplies
  record.35.v10 record.35.v11 wff_logbinop record.35.v10 wff_logbinop record.35.v7 record.35.v8 record.35.v9 wff_between logbinopand record.35.v8 record.35.v9 wff_le record.35.v7 record.35.v8 wff_le wff_logbinop logbinopiff logbinopand record.35.v8 record.35.v9 wff_le
  record.35.v7 record.35.v8 wff_le wff_logbinop record.35.v7 record.35.v8 record.35.v9 wff_between wff_logbinop logbinopimplies logbinopiff logbinopand record.35.v8 record.35.v9 wff_le record.35.v7 record.35.v8 wff_le wff_logbinop record.35.v7 record.35.v8 record.35.v9
  wff_between wff_logbinop logbinopimplies logbinopimplies record.35.v10 record.35.v11 wff_logbinop record.35.v10 wff_logbinop wff_logbinop record.35.v7 record.35.v8 record.35.v9 df-between logbinopiff logbinopand record.35.v8 record.35.v9 wff_le record.35.v7 record.35.v8 wff_le
  wff_logbinop record.35.v7 record.35.v8 record.35.v9 wff_between wff_logbinop logbinopimplies logbinopimplies record.35.v10 record.35.v11 wff_logbinop record.35.v10 wff_logbinop ax-1 ax-mp alpha_1 ax-mp record.35.h0 ax-mp alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.36.v0 $f var v33v0 $.
record.36.v1 $f var v33v1 $.
record.36.v2 $f var v33v2 $.
record.36.v3 $f QUANT v33v3 $.
record.36.v4 $f var v33v4 $.
record.36.v5 $f wff v33v5 $.
record.36.v6 $f wff v33v6 $.
record.36.v7 $f wff v33v7 $.
record.36.v8 $f var v33v8 $.
record.36.v9 $f wff v33v9 $.
record.36.v10 $f wff v33v10 $.
record.36.v11 $f wff v33v11 $.
record.36.v12 $f var v33v12 $.
$d v33v12 v33v11 $.
$d v33v12 v33v10 $.
$d v33v12 v33v4 $.
$d v33v12 v33v2 $.
$d v33v12 v33v1 $.
$d v33v12 v33v0 $.
$d v33v11 v33v4 $.
$d v33v11 v33v2 $.
$d v33v11 v33v1 $.
$d v33v11 v33v0 $.
$d v33v10 v33v4 $.
$d v33v10 v33v2 $.
$d v33v10 v33v1 $.
$d v33v10 v33v0 $.
$d v33v9 v33v8 $.
$d v33v8 v33v7 $.
record.36.h0 $e |- implies implies v33v7 forall v33v8 implies v33v9 v33v7 implies implies iff v33v10 v33v11 forall v33v12 implies v33v11 v33v10 iff v33v5 v33v6 $.
record.36 $p |- forall v33v0 forall v33v1 forall v33v2 iff v33v3 v33v4 v33v5 v33v3 v33v4 v33v6 $=
  logbinopimplies record.36.v12 quant_all logbinopimplies record.36.v10 record.36.v11 wff_logbinop wff_quant logbinopiff record.36.v11 record.36.v10 wff_logbinop wff_logbinop record.36.v0 quant_all record.36.v1 quant_all record.36.v2 quant_all logbinopiff record.36.v4 record.36.v3
  record.36.v6 wff_quant record.36.v4 record.36.v3 record.36.v5 wff_quant wff_logbinop wff_quant wff_quant wff_quant record.36.v12 logbinopiff record.36.v11 record.36.v10 wff_logbinop logbinopimplies record.36.v10 record.36.v11 wff_logbinop record.36.v10 record.36.v11 bi2
  alpha_2 record.36.v0 logbinopimplies record.36.v12 quant_all logbinopimplies record.36.v10 record.36.v11 wff_logbinop wff_quant logbinopiff record.36.v11 record.36.v10 wff_logbinop wff_logbinop record.36.v1 quant_all record.36.v2 quant_all logbinopiff record.36.v4 record.36.v3
  record.36.v6 wff_quant record.36.v4 record.36.v3 record.36.v5 wff_quant wff_logbinop wff_quant wff_quant record.36.v1 logbinopimplies record.36.v12 quant_all logbinopimplies record.36.v10 record.36.v11 wff_logbinop wff_quant logbinopiff record.36.v11 record.36.v10 wff_logbinop
  wff_logbinop record.36.v2 quant_all logbinopiff record.36.v4 record.36.v3 record.36.v6 wff_quant record.36.v4 record.36.v3 record.36.v5 wff_quant wff_logbinop wff_quant record.36.v2 logbinopimplies record.36.v12 quant_all logbinopimplies record.36.v10 record.36.v11 wff_logbinop
  wff_quant logbinopiff record.36.v11 record.36.v10 wff_logbinop wff_logbinop logbinopiff record.36.v4 record.36.v3 record.36.v6 wff_quant record.36.v4 record.36.v3 record.36.v5 wff_quant wff_logbinop record.36.v4 record.36.v3 logbinopimplies record.36.v12 quant_all logbinopimplies
  record.36.v10 record.36.v11 wff_logbinop wff_quant logbinopiff record.36.v11 record.36.v10 wff_logbinop wff_logbinop record.36.v5 record.36.v6 logbinopimplies record.36.v8 quant_all logbinopimplies record.36.v7 record.36.v9 wff_logbinop wff_quant record.36.v7 wff_logbinop logbinopimplies
  logbinopiff record.36.v6 record.36.v5 wff_logbinop logbinopimplies record.36.v12 quant_all logbinopimplies record.36.v10 record.36.v11 wff_logbinop wff_quant logbinopiff record.36.v11 record.36.v10 wff_logbinop wff_logbinop wff_logbinop record.36.v8 record.36.v7 logbinopimplies record.36.v7
  record.36.v9 wff_logbinop record.36.v7 record.36.v9 ax-1 alpha_2 record.36.h0 ax-mp alpha_1 alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.37.v0 $f wff v33v0 $.
record.37.v1 $f wff v33v1 $.
record.37.v2 $f wff v33v2 $.
record.37.v3 $f wff v33v3 $.
record.37.h0 $e |- implies v33v1 implies implies v33v2 v33v3 v33v0 $.
record.37.h1 $e |- implies implies iff v33v3 v33v2 implies v33v2 v33v3 v33v1 $.
record.37.h2 $e |- iff v33v3 v33v2 $.
record.37 $p |- v33v0 $=
  logbinopimplies record.37.v3 record.37.v2 wff_logbinop record.37.v0 logbinopiff record.37.v2 record.37.v3 wff_logbinop logbinopimplies record.37.v3 record.37.v2 wff_logbinop record.37.h2 record.37.v3 record.37.v2 bi2 ax-mp record.37.v1 logbinopimplies record.37.v0 logbinopimplies
  record.37.v3 record.37.v2 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.37.v3 record.37.v2 wff_logbinop logbinopiff record.37.v2 record.37.v3 wff_logbinop wff_logbinop record.37.v1 record.37.v3 record.37.v2 bi2 record.37.h1 ax-mp record.37.h0 ax-mp
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.38.v0 $f wff v33v0 $.
record.38.v1 $f wff v33v1 $.
record.38.v2 $f term v33v2 $.
record.38.v3 $f term v33v3 $.
record.38.v4 $f term v33v4 $.
record.38.v5 $f term v33v5 $.
record.38.v6 $f term v33v6 $.
record.38.v7 $f var v33v7 $.
record.38.v8 $f wff v33v8 $.
$d v33v8 v33v7 $.
$d v33v7 v33v1 $.
record.38.h0 $e |- v33v1 $.
record.38.h1 $e |- implies iff sqrtinterval v33v2 v33v3 v33v4 v33v5 v33v6 and sqrtlower v33v2 v33v3 v33v4 sqrtupper v33v2 v33v5 v33v6 implies forall v33v7 implies v33v8 v33v1 v33v0 $.
record.38 $p |- v33v0 $=
  record.38.v7 quant_all logbinopimplies record.38.v1 record.38.v8 wff_logbinop wff_quant record.38.v0 record.38.v1 record.38.v7 quant_all logbinopimplies record.38.v1 record.38.v8 wff_logbinop wff_quant record.38.h0 record.38.v7 record.38.v1 logbinopimplies record.38.v1 record.38.v8
  wff_logbinop record.38.v1 record.38.v8 ax-1 alpha_2 ax-mp logbinopiff logbinopand record.38.v2 record.38.v5 record.38.v6 wff_sqrtupper record.38.v2 record.38.v3 record.38.v4 wff_sqrtlower wff_logbinop record.38.v2 record.38.v3 record.38.v4 record.38.v5 record.38.v6
  wff_sqrtinterval wff_logbinop logbinopimplies record.38.v0 record.38.v7 quant_all logbinopimplies record.38.v1 record.38.v8 wff_logbinop wff_quant wff_logbinop record.38.v2 record.38.v3 record.38.v4 record.38.v5 record.38.v6 df-sqrtinterval record.38.h1 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.39.v0 $f wff v33v0 $.
record.39.v1 $f var v33v1 $.
record.39.v2 $f var v33v2 $.
record.39.v3 $f QUANT v33v3 $.
record.39.v4 $f var v33v4 $.
record.39.v5 $f QUANT v33v5 $.
record.39.v6 $f var v33v6 $.
record.39.v7 $f QUANT v33v7 $.
record.39.v8 $f var v33v8 $.
record.39.v9 $f wff v33v9 $.
record.39.v10 $f wff v33v10 $.
record.39.v11 $f wff v33v11 $.
record.39.v12 $f term v33v12 $.
record.39.v13 $f term v33v13 $.
record.39.v14 $f var v33v14 $.
$d v33v14 v33v13 $.
$d v33v14 v33v12 $.
$d v33v14 v33v8 $.
$d v33v14 v33v6 $.
$d v33v14 v33v4 $.
$d v33v14 v33v2 $.
$d v33v13 v33v8 $.
$d v33v13 v33v6 $.
$d v33v13 v33v4 $.
$d v33v13 v33v2 $.
$d v33v12 v33v8 $.
$d v33v12 v33v6 $.
$d v33v12 v33v4 $.
$d v33v12 v33v2 $.
$d v33v1 v33v0 $.
record.39.h0 $e |- v33v11 $.
record.39.h1 $e |- implies v33v11 implies iff quadraticresidue v33v12 v33v13 and positive v33v13 exists v33v14 congruent * v33v14 v33v14 v33v12 v33v13 iff v33v9 v33v10 $.
record.39 $p |- implies v33v0 forall v33v1 forall v33v2 iff v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v10 $=
  record.39.v1 record.39.v0 record.39.v2 quant_all logbinopiff record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v10 wff_quant wff_quant wff_quant record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v9
  wff_quant wff_quant wff_quant wff_logbinop wff_quant record.39.v2 quant_all logbinopiff record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v10 wff_quant wff_quant wff_quant record.39.v4 record.39.v3 record.39.v6 record.39.v5
  record.39.v8 record.39.v7 record.39.v9 wff_quant wff_quant wff_quant wff_logbinop wff_quant logbinopimplies record.39.v2 quant_all logbinopiff record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v10 wff_quant wff_quant wff_quant
  record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v9 wff_quant wff_quant wff_quant wff_logbinop wff_quant record.39.v0 wff_logbinop logbinopiff logbinopand record.39.v14 quant_ex record.39.v14 tvar record.39.v14 tvar
  binop_times tbinop record.39.v12 record.39.v13 wff_congruent wff_quant record.39.v13 wff_positive wff_logbinop record.39.v12 record.39.v13 wff_quadraticresidue wff_logbinop record.39.v2 quant_all logbinopiff record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7
  record.39.v10 wff_quant wff_quant wff_quant record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v9 wff_quant wff_quant wff_quant wff_logbinop wff_quant record.39.v12 record.39.v13 record.39.v14 df-quadraticresidue record.39.v2 logbinopiff
  logbinopand record.39.v14 quant_ex record.39.v14 tvar record.39.v14 tvar binop_times tbinop record.39.v12 record.39.v13 wff_congruent wff_quant record.39.v13 wff_positive wff_logbinop record.39.v12 record.39.v13 wff_quadraticresidue wff_logbinop logbinopiff record.39.v4
  record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v10 wff_quant wff_quant wff_quant record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v9 wff_quant wff_quant wff_quant wff_logbinop record.39.v4 record.39.v3
  logbinopiff logbinopand record.39.v14 quant_ex record.39.v14 tvar record.39.v14 tvar binop_times tbinop record.39.v12 record.39.v13 wff_congruent wff_quant record.39.v13 wff_positive wff_logbinop record.39.v12 record.39.v13 wff_quadraticresidue wff_logbinop record.39.v6
  record.39.v5 record.39.v8 record.39.v7 record.39.v9 wff_quant wff_quant record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v10 wff_quant wff_quant record.39.v6 record.39.v5 logbinopiff logbinopand record.39.v14 quant_ex record.39.v14 tvar record.39.v14
  tvar binop_times tbinop record.39.v12 record.39.v13 wff_congruent wff_quant record.39.v13 wff_positive wff_logbinop record.39.v12 record.39.v13 wff_quadraticresidue wff_logbinop record.39.v8 record.39.v7 record.39.v9 wff_quant record.39.v8 record.39.v7 record.39.v10 wff_quant
  record.39.v8 record.39.v7 logbinopiff logbinopand record.39.v14 quant_ex record.39.v14 tvar record.39.v14 tvar binop_times tbinop record.39.v12 record.39.v13 wff_congruent wff_quant record.39.v13 wff_positive wff_logbinop record.39.v12 record.39.v13 wff_quadraticresidue
  wff_logbinop record.39.v9 record.39.v10 record.39.v11 logbinopimplies logbinopiff record.39.v10 record.39.v9 wff_logbinop logbinopiff logbinopand record.39.v14 quant_ex record.39.v14 tvar record.39.v14 tvar binop_times tbinop record.39.v12 record.39.v13 wff_congruent
  wff_quant record.39.v13 wff_positive wff_logbinop record.39.v12 record.39.v13 wff_quadraticresidue wff_logbinop wff_logbinop record.39.h0 record.39.h1 ax-mp alpha_1 alpha_1 alpha_1 alpha_2 ax-mp record.39.v2 quant_all logbinopiff record.39.v4 record.39.v3
  record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v10 wff_quant wff_quant wff_quant record.39.v4 record.39.v3 record.39.v6 record.39.v5 record.39.v8 record.39.v7 record.39.v9 wff_quant wff_quant wff_quant wff_logbinop wff_quant record.39.v0 ax-1
  ax-mp alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.40.v0 $f wff v33v0 $.
record.40.v1 $f wff v33v1 $.
record.40.v2 $f term v33v2 $.
record.40.v3 $f term v33v3 $.
record.40.v4 $f term v33v4 $.
record.40.v5 $f term v33v5 $.
record.40.h0 $e |- implies iff ratlt v33v2 v33v3 v33v4 v33v5 and < 0 v33v3 and < 0 v33v5 < * v33v2 v33v5 * v33v4 v33v3 iff not v33v1 not v33v0 $.
record.40 $p |- implies v33v0 v33v1 $=
  logbinopimplies record.40.v0 wff_not record.40.v1 wff_not wff_logbinop logbinopimplies record.40.v1 record.40.v0 wff_logbinop logbinopiff record.40.v0 wff_not record.40.v1 wff_not wff_logbinop logbinopimplies record.40.v0 wff_not record.40.v1 wff_not wff_logbinop
  logbinopiff logbinopand logbinopand record.40.v2 record.40.v5 binop_times tbinop record.40.v4 record.40.v3 binop_times tbinop binpred_less_than wff_atom tzero record.40.v5 binpred_less_than wff_atom wff_logbinop tzero record.40.v3 binpred_less_than wff_atom
  wff_logbinop record.40.v2 record.40.v3 record.40.v4 record.40.v5 wff_ratlt wff_logbinop logbinopiff record.40.v0 wff_not record.40.v1 wff_not wff_logbinop record.40.v2 record.40.v3 record.40.v4 record.40.v5 df-ratlt record.40.h0 ax-mp record.40.v1 wff_not
  record.40.v0 wff_not bi1 ax-mp record.40.v1 record.40.v0 ax-3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.41.v0 $f var v33v0 $.
record.41.v1 $f var v33v1 $.
record.41.v2 $f wff v33v2 $.
record.41.v3 $f wff v33v3 $.
record.41.v4 $f wff v33v4 $.
record.41.v5 $f var v33v5 $.
record.41.v6 $f var v33v6 $.
record.41.v7 $f wff v33v7 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
record.41.h0 $e |- v33v4 $.
record.41.h1 $e |- implies forall v33v5 forall v33v6 implies v33v7 v33v4 implies v33v3 v33v2 $.
record.41 $p |- forall v33v0 forall v33v1 implies implies v33v2 v33v3 iff v33v3 v33v2 $=
  logbinopimplies record.41.v2 record.41.v3 wff_logbinop record.41.v0 quant_all record.41.v1 quant_all logbinopimplies logbinopiff record.41.v2 record.41.v3 wff_logbinop logbinopimplies record.41.v3 record.41.v2 wff_logbinop wff_logbinop wff_quant wff_quant record.41.v5 quant_all
  record.41.v6 quant_all logbinopimplies record.41.v4 record.41.v7 wff_logbinop wff_quant wff_quant logbinopimplies record.41.v2 record.41.v3 wff_logbinop record.41.v4 record.41.v5 quant_all record.41.v6 quant_all logbinopimplies record.41.v4 record.41.v7 wff_logbinop wff_quant
  wff_quant record.41.h0 record.41.v5 record.41.v4 record.41.v6 quant_all logbinopimplies record.41.v4 record.41.v7 wff_logbinop wff_quant record.41.v6 record.41.v4 logbinopimplies record.41.v4 record.41.v7 wff_logbinop record.41.v4 record.41.v7 ax-1 alpha_2 alpha_2
  ax-mp record.41.h1 ax-mp record.41.v0 logbinopimplies record.41.v2 record.41.v3 wff_logbinop record.41.v1 quant_all logbinopimplies logbinopiff record.41.v2 record.41.v3 wff_logbinop logbinopimplies record.41.v3 record.41.v2 wff_logbinop wff_logbinop wff_quant record.41.v1
  logbinopimplies record.41.v2 record.41.v3 wff_logbinop logbinopimplies logbinopiff record.41.v2 record.41.v3 wff_logbinop logbinopimplies record.41.v3 record.41.v2 wff_logbinop wff_logbinop record.41.v3 record.41.v2 bi3 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.42.v0 $f var v33v0 $.
record.42.v1 $f QUANT v33v1 $.
record.42.v2 $f var v33v2 $.
record.42.v3 $f QUANT v33v3 $.
record.42.v4 $f var v33v4 $.
record.42.v5 $f wff v33v5 $.
record.42.v6 $f wff v33v6 $.
record.42.v7 $f term v33v7 $.
record.42.v8 $f term v33v8 $.
record.42.v9 $f term v33v9 $.
record.42.v10 $f var v33v10 $.
record.42.v11 $f wff v33v11 $.
record.42.v12 $f term v33v12 $.
record.42.v13 $f term v33v13 $.
record.42.v14 $f term v33v14 $.
$d v33v14 v33v10 $.
$d v33v14 v33v4 $.
$d v33v14 v33v2 $.
$d v33v14 v33v0 $.
$d v33v13 v33v10 $.
$d v33v13 v33v4 $.
$d v33v13 v33v2 $.
$d v33v13 v33v0 $.
$d v33v12 v33v10 $.
$d v33v12 v33v4 $.
$d v33v12 v33v2 $.
$d v33v12 v33v0 $.
$d v33v11 v33v4 $.
$d v33v11 v33v2 $.
$d v33v11 v33v0 $.
$d v33v10 v33v4 $.
$d v33v10 v33v2 $.
$d v33v10 v33v0 $.
record.42.h0 $e |- implies iff qvalid v33v7 v33v8 v33v9 positive v33v9 implies forall v33v10 implies v33v11 iff qvalid v33v12 v33v13 v33v14 positive v33v14 iff v33v5 v33v6 $.
record.42 $p |- forall v33v0 iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v1 v33v2 v33v3 v33v4 v33v6 $=
  record.42.v10 quant_all logbinopimplies logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop wff_quant record.42.v0 quant_all logbinopiff record.42.v2 record.42.v1 record.42.v4 record.42.v3 record.42.v6
  wff_quant wff_quant record.42.v2 record.42.v1 record.42.v4 record.42.v3 record.42.v5 wff_quant wff_quant wff_logbinop wff_quant logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v10 quant_all logbinopimplies
  logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop wff_quant record.42.v12 record.42.v13 record.42.v14 df-qvalid record.42.v10 logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14
  wff_qvalid wff_logbinop logbinopimplies logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11
  ax-1 alpha_2 ax-mp record.42.v0 record.42.v10 quant_all logbinopimplies logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop wff_quant logbinopiff record.42.v2 record.42.v1 record.42.v4
  record.42.v3 record.42.v6 wff_quant wff_quant record.42.v2 record.42.v1 record.42.v4 record.42.v3 record.42.v5 wff_quant wff_quant wff_logbinop record.42.v2 record.42.v1 record.42.v10 quant_all logbinopimplies logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13
  record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop wff_quant record.42.v4 record.42.v3 record.42.v5 wff_quant record.42.v4 record.42.v3 record.42.v6 wff_quant record.42.v4 record.42.v3 record.42.v10 quant_all logbinopimplies logbinopiff record.42.v14 wff_positive
  record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop wff_quant record.42.v5 record.42.v6 logbinopiff record.42.v9 wff_positive record.42.v7 record.42.v8 record.42.v9 wff_qvalid wff_logbinop logbinopimplies logbinopiff record.42.v6 record.42.v5
  wff_logbinop record.42.v10 quant_all logbinopimplies logbinopiff record.42.v14 wff_positive record.42.v12 record.42.v13 record.42.v14 wff_qvalid wff_logbinop record.42.v11 wff_logbinop wff_quant wff_logbinop record.42.v7 record.42.v8 record.42.v9 df-qvalid record.42.h0 ax-mp
  alpha_1 alpha_1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.43.v0 $f var v33v0 $.
record.43.v1 $f QUANT v33v1 $.
record.43.v2 $f var v33v2 $.
record.43.v3 $f QUANT v33v3 $.
record.43.v4 $f var v33v4 $.
record.43.v5 $f QUANT v33v5 $.
record.43.v6 $f var v33v6 $.
record.43.v7 $f wff v33v7 $.
record.43.v8 $f wff v33v8 $.
record.43.v9 $f wff v33v9 $.
record.43.v10 $f wff v33v10 $.
record.43.v11 $f wff v33v11 $.
$d v33v11 v33v6 $.
$d v33v11 v33v4 $.
$d v33v11 v33v2 $.
$d v33v11 v33v0 $.
$d v33v10 v33v6 $.
$d v33v10 v33v4 $.
$d v33v10 v33v2 $.
$d v33v10 v33v0 $.
record.43.h0 $e |- v33v9 $.
record.43.h1 $e |- implies v33v9 implies not iff v33v7 v33v8 not implies implies not v33v10 not v33v11 implies v33v11 v33v10 $.
record.43 $p |- forall v33v0 iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v8 $=
  logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop record.43.v0 quant_all logbinopiff record.43.v2 record.43.v1 record.43.v4 record.43.v3 record.43.v6 record.43.v5 record.43.v8
  wff_quant wff_quant wff_quant record.43.v2 record.43.v1 record.43.v4 record.43.v3 record.43.v6 record.43.v5 record.43.v7 wff_quant wff_quant wff_quant wff_logbinop wff_quant record.43.v10 record.43.v11 ax-3 record.43.v0 logbinopimplies logbinopimplies record.43.v10
  record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop logbinopiff record.43.v2 record.43.v1 record.43.v4 record.43.v3 record.43.v6 record.43.v5 record.43.v8 wff_quant wff_quant wff_quant record.43.v2 record.43.v1
  record.43.v4 record.43.v3 record.43.v6 record.43.v5 record.43.v7 wff_quant wff_quant wff_quant wff_logbinop record.43.v2 record.43.v1 logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop
  wff_logbinop record.43.v4 record.43.v3 record.43.v6 record.43.v5 record.43.v7 wff_quant wff_quant record.43.v4 record.43.v3 record.43.v6 record.43.v5 record.43.v8 wff_quant wff_quant record.43.v4 record.43.v3 logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop
  logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop record.43.v6 record.43.v5 record.43.v7 wff_quant record.43.v6 record.43.v5 record.43.v8 wff_quant record.43.v6 record.43.v5 logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop
  logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop record.43.v7 record.43.v8 logbinopimplies logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop
  wff_not logbinopiff record.43.v8 record.43.v7 wff_logbinop wff_not wff_logbinop logbinopimplies logbinopiff record.43.v8 record.43.v7 wff_logbinop logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not
  wff_logbinop wff_logbinop wff_logbinop record.43.v9 logbinopimplies logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop wff_not logbinopiff record.43.v8 record.43.v7 wff_logbinop
  wff_not wff_logbinop record.43.h0 record.43.h1 ax-mp logbinopiff record.43.v8 record.43.v7 wff_logbinop logbinopimplies logbinopimplies record.43.v10 record.43.v11 wff_logbinop logbinopimplies record.43.v11 wff_not record.43.v10 wff_not wff_logbinop wff_logbinop ax-3
  ax-mp alpha_1 alpha_1 alpha_1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.44.v0 $f wff v33v0 $.
record.44.v1 $f var v33v1 $.
record.44.v2 $f var v33v2 $.
record.44.v3 $f wff v33v3 $.
record.44.v4 $f var v33v4 $.
record.44.v5 $f wff v33v5 $.
record.44.v6 $f wff v33v6 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.44.h0 $e |- not forall v33v4 implies implies implies not v33v5 not v33v6 v33v6 implies implies not v33v5 not v33v6 v33v5 $.
record.44 $p |- implies v33v0 forall v33v1 forall v33v2 v33v3 $=
  record.44.v1 record.44.v0 record.44.v2 quant_all record.44.v3 wff_quant record.44.v2 record.44.v0 record.44.v3 logbinopimplies record.44.v0 wff_not record.44.v3 wff_not wff_logbinop logbinopimplies record.44.v3 record.44.v0 wff_logbinop record.44.v0 wff_not logbinopimplies
  record.44.v0 wff_not record.44.v3 wff_not wff_logbinop record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not
  record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop wff_quant record.44.v0 wff_not logbinopimplies logbinopimplies record.44.v5 record.44.v6 wff_logbinop logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop record.44.v4 quant_all
  logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop wff_quant record.44.v5
  record.44.v6 ax-3 record.44.v4 logbinopimplies logbinopimplies record.44.v5 record.44.v6 wff_logbinop logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5
  wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop record.44.v6 record.44.v5 ax-2
  alpha_2 ax-mp logbinopimplies record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not
  wff_logbinop wff_logbinop wff_logbinop wff_quant wff_not record.44.v0 wff_not wff_not wff_logbinop logbinopimplies record.44.v0 wff_not record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not
  wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop wff_quant wff_logbinop record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not
  record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop wff_quant wff_not logbinopimplies record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5
  logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop wff_quant wff_not record.44.v0 wff_not wff_not
  wff_logbinop record.44.h0 record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop
  wff_logbinop wff_logbinop wff_quant wff_not record.44.v0 wff_not wff_not ax-1 ax-mp record.44.v0 wff_not record.44.v4 quant_all logbinopimplies logbinopimplies record.44.v5 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop
  wff_logbinop logbinopimplies record.44.v6 logbinopimplies record.44.v6 wff_not record.44.v5 wff_not wff_logbinop wff_logbinop wff_logbinop wff_quant ax-3 ax-mp ax-mp record.44.v0 wff_not record.44.v3 wff_not ax-1 ax-mp record.44.v3
  record.44.v0 ax-3 ax-mp alpha_2 alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 $.
record.45.v0 $f wff v33v0 $.
record.45.v1 $f var v33v1 $.
record.45.v2 $f var v33v2 $.
record.45.v3 $f term v33v3 $.
record.45.v4 $f term v33v4 $.
record.45.v5 $f term v33v5 $.
record.45.v6 $f term v33v6 $.
record.45.v7 $f wff v33v7 $.
record.45.v8 $f wff v33v8 $.
record.45.v9 $f wff v33v9 $.
record.45.v10 $f var v33v10 $.
record.45.v11 $f term v33v11 $.
record.45.v12 $f term v33v12 $.
record.45.v13 $f term v33v13 $.
record.45.v14 $f term v33v14 $.
$d v33v14 v33v10 $.
$d v33v13 v33v10 $.
$d v33v12 v33v10 $.
$d v33v11 v33v10 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
record.45.h0 $e |- implies forall v33v1 forall v33v2 implies seqat v33v3 v33v4 v33v5 v33v6 beta v33v3 v33v4 v33v5 v33v6 implies implies implies v33v7 implies v33v8 v33v9 implies implies v33v7 v33v8 implies v33v7 v33v9 implies forall v33v10 implies seqat v33v11 v33v12 v33v13 v33v14 beta v33v11 v33v12 v33v13 v33v14 v33v0 $.
record.45 $p |- v33v0 $=
  record.45.v10 quant_all logbinopimplies record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_beta record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop wff_quant record.45.v0 logbinopiff record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_beta
  record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop record.45.v10 quant_all logbinopimplies record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_beta record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop wff_quant record.45.v11
  record.45.v12 record.45.v13 record.45.v14 df-seqat record.45.v10 logbinopiff record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_beta record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop logbinopimplies record.45.v11 record.45.v12 record.45.v13 record.45.v14
  wff_beta record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_beta bi1 alpha_2 ax-mp logbinopimplies logbinopimplies
  logbinopimplies record.45.v9 record.45.v7 wff_logbinop logbinopimplies record.45.v8 record.45.v7 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.45.v9 record.45.v8 wff_logbinop record.45.v7 wff_logbinop wff_logbinop logbinopimplies record.45.v0 record.45.v10 quant_all logbinopimplies
  record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_beta record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop wff_quant wff_logbinop record.45.v7 record.45.v8 record.45.v9 ax-2 record.45.v1 quant_all record.45.v2 quant_all logbinopimplies
  record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat wff_logbinop wff_quant wff_quant logbinopimplies logbinopimplies record.45.v0 record.45.v10 quant_all logbinopimplies record.45.v11 record.45.v12 record.45.v13
  record.45.v14 wff_beta record.45.v11 record.45.v12 record.45.v13 record.45.v14 wff_seqat wff_logbinop wff_quant wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.45.v9 record.45.v7 wff_logbinop logbinopimplies record.45.v8 record.45.v7 wff_logbinop wff_logbinop logbinopimplies
  logbinopimplies record.45.v9 record.45.v8 wff_logbinop record.45.v7 wff_logbinop wff_logbinop wff_logbinop logbinopiff record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat wff_logbinop record.45.v1 quant_all
  record.45.v2 quant_all logbinopimplies record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat wff_logbinop wff_quant wff_quant record.45.v3 record.45.v4 record.45.v5 record.45.v6 df-seqat record.45.v1
  logbinopiff record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat wff_logbinop record.45.v2 quant_all logbinopimplies record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta record.45.v3 record.45.v4
  record.45.v5 record.45.v6 wff_seqat wff_logbinop wff_quant record.45.v2 logbinopiff record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat wff_logbinop logbinopimplies record.45.v3 record.45.v4 record.45.v5
  record.45.v6 wff_beta record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat wff_logbinop record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_seqat record.45.v3 record.45.v4 record.45.v5 record.45.v6 wff_beta bi1 alpha_2 alpha_2 ax-mp
  record.45.h0 ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.46.v0 $f QUANT v33v0 $.
record.46.v1 $f var v33v1 $.
record.46.v2 $f wff v33v2 $.
record.46.v3 $f wff v33v3 $.
record.46.v4 $f wff v33v4 $.
record.46.v5 $f wff v33v5 $.
record.46.v6 $f QUANT v33v6 $.
record.46.v7 $f var v33v7 $.
record.46.v8 $f wff v33v8 $.
record.46.v9 $f wff v33v9 $.
$d v33v9 v33v1 $.
$d v33v8 v33v1 $.
$d v33v7 v33v5 $.
$d v33v7 v33v1 $.
$d v33v6 v33v1 $.
$d v33v5 v33v1 $.
record.46.h0 $e |- v33v4 $.
record.46.h1 $e |- implies v33v4 implies implies v33v5 iff v33v6 v33v7 v33v8 v33v6 v33v7 v33v9 iff v33v2 v33v3 $.
record.46.h2 $e |- iff v33v8 v33v9 $.
record.46 $p |- iff v33v0 v33v1 v33v2 v33v0 v33v1 v33v3 $=
  logbinopimplies logbinopiff record.46.v7 record.46.v6 record.46.v9 wff_quant record.46.v7 record.46.v6 record.46.v8 wff_quant wff_logbinop record.46.v5 wff_logbinop logbinopiff record.46.v1 record.46.v0 record.46.v3 wff_quant record.46.v1 record.46.v0 record.46.v2 wff_quant
  wff_logbinop record.46.v7 record.46.v6 record.46.v5 record.46.v8 record.46.v9 logbinopiff record.46.v9 record.46.v8 wff_logbinop logbinopimplies logbinopiff record.46.v9 record.46.v8 wff_logbinop record.46.v5 wff_logbinop record.46.h2 logbinopiff record.46.v9 record.46.v8 wff_logbinop
  record.46.v5 ax-1 ax-mp alpha_1 record.46.v1 record.46.v0 logbinopimplies logbinopiff record.46.v7 record.46.v6 record.46.v9 wff_quant record.46.v7 record.46.v6 record.46.v8 wff_quant wff_logbinop record.46.v5 wff_logbinop record.46.v2 record.46.v3 record.46.v4
  logbinopimplies logbinopiff record.46.v3 record.46.v2 wff_logbinop logbinopimplies logbinopiff record.46.v7 record.46.v6 record.46.v9 wff_quant record.46.v7 record.46.v6 record.46.v8 wff_quant wff_logbinop record.46.v5 wff_logbinop wff_logbinop record.46.h0 record.46.h1 ax-mp
  alpha_1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.47.v0 $f wff v33v0 $.
record.47.v1 $f wff v33v1 $.
record.47.v2 $f wff v33v2 $.
record.47.v3 $f wff v33v3 $.
record.47.v4 $f wff v33v4 $.
record.47.v5 $f var v33v5 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
record.47.h0 $e |- implies v33v2 implies v33v3 v33v4 $.
record.47.h1 $e |- implies forall v33v5 implies implies v33v2 v33v3 implies v33v2 v33v4 iff not v33v0 not v33v1 $.
record.47 $p |- implies v33v0 v33v1 $=
  logbinopimplies record.47.v0 wff_not record.47.v1 wff_not wff_logbinop logbinopimplies record.47.v1 record.47.v0 wff_logbinop logbinopiff record.47.v1 wff_not record.47.v0 wff_not wff_logbinop logbinopimplies record.47.v0 wff_not record.47.v1 wff_not wff_logbinop
  record.47.v5 quant_all logbinopimplies logbinopimplies record.47.v4 record.47.v2 wff_logbinop logbinopimplies record.47.v3 record.47.v2 wff_logbinop wff_logbinop wff_quant logbinopiff record.47.v1 wff_not record.47.v0 wff_not wff_logbinop logbinopimplies logbinopimplies record.47.v4
  record.47.v3 wff_logbinop record.47.v2 wff_logbinop record.47.v5 quant_all logbinopimplies logbinopimplies record.47.v4 record.47.v2 wff_logbinop logbinopimplies record.47.v3 record.47.v2 wff_logbinop wff_logbinop wff_quant record.47.h0 record.47.v5 logbinopimplies logbinopimplies record.47.v4
  record.47.v3 wff_logbinop record.47.v2 wff_logbinop logbinopimplies logbinopimplies record.47.v4 record.47.v2 wff_logbinop logbinopimplies record.47.v3 record.47.v2 wff_logbinop wff_logbinop record.47.v2 record.47.v3 record.47.v4 ax-2 alpha_2 ax-mp record.47.h1 ax-mp
  record.47.v0 wff_not record.47.v1 wff_not bi2 ax-mp record.47.v1 record.47.v0 ax-3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.48.v0 $f QUANT v33v0 $.
record.48.v1 $f var v33v1 $.
record.48.v2 $f QUANT v33v2 $.
record.48.v3 $f var v33v3 $.
record.48.v4 $f wff v33v4 $.
record.48.v5 $f wff v33v5 $.
record.48.v6 $f QUANT v33v6 $.
record.48.v7 $f var v33v7 $.
record.48.v8 $f wff v33v8 $.
record.48.v9 $f QUANT v33v9 $.
record.48.v10 $f var v33v10 $.
$d v33v10 v33v4 $.
$d v33v10 v33v3 $.
$d v33v10 v33v1 $.
$d v33v9 v33v3 $.
$d v33v9 v33v1 $.
$d v33v8 v33v3 $.
$d v33v8 v33v1 $.
$d v33v7 v33v4 $.
$d v33v7 v33v3 $.
$d v33v7 v33v1 $.
$d v33v6 v33v3 $.
$d v33v6 v33v1 $.
$d v33v5 v33v3 $.
$d v33v5 v33v1 $.
$d v33v4 v33v3 $.
$d v33v4 v33v1 $.
record.48.h0 $e |- implies v33v4 iff v33v6 v33v7 v33v5 v33v6 v33v7 v33v8 $.
record.48.h1 $e |- implies implies v33v4 iff v33v9 v33v10 v33v6 v33v7 v33v5 v33v9 v33v10 v33v6 v33v7 v33v8 iff v33v4 v33v5 $.
record.48 $p |- implies v33v0 v33v1 v33v2 v33v3 v33v4 v33v0 v33v1 v33v2 v33v3 v33v5 $=
  logbinopiff record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v5 wff_quant wff_quant record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v4 wff_quant wff_quant wff_logbinop logbinopimplies record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v5
  wff_quant wff_quant record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v4 wff_quant wff_quant wff_logbinop logbinopimplies logbinopiff record.48.v10 record.48.v9 record.48.v7 record.48.v6 record.48.v8 wff_quant wff_quant record.48.v10 record.48.v9 record.48.v7
  record.48.v6 record.48.v5 wff_quant wff_quant wff_logbinop record.48.v4 wff_logbinop logbinopiff record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v5 wff_quant wff_quant record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v4 wff_quant wff_quant
  wff_logbinop record.48.v10 record.48.v9 record.48.v4 record.48.v7 record.48.v6 record.48.v5 wff_quant record.48.v7 record.48.v6 record.48.v8 wff_quant record.48.h0 alpha_1 record.48.v1 record.48.v0 logbinopimplies logbinopiff record.48.v10 record.48.v9 record.48.v7 record.48.v6
  record.48.v8 wff_quant wff_quant record.48.v10 record.48.v9 record.48.v7 record.48.v6 record.48.v5 wff_quant wff_quant wff_logbinop record.48.v4 wff_logbinop record.48.v3 record.48.v2 record.48.v4 wff_quant record.48.v3 record.48.v2 record.48.v5 wff_quant record.48.v3
  record.48.v2 logbinopimplies logbinopiff record.48.v10 record.48.v9 record.48.v7 record.48.v6 record.48.v8 wff_quant wff_quant record.48.v10 record.48.v9 record.48.v7 record.48.v6 record.48.v5 wff_quant wff_quant wff_logbinop record.48.v4 wff_logbinop record.48.v4 record.48.v5
  record.48.h1 alpha_1 alpha_1 ax-mp record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v4 wff_quant wff_quant record.48.v1 record.48.v0 record.48.v3 record.48.v2 record.48.v5 wff_quant wff_quant bi1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.49.v0 $f var v33v0 $.
record.49.v1 $f wff v33v1 $.
record.49.v2 $f var v33v2 $.
record.49.v3 $f wff v33v3 $.
record.49.v4 $f wff v33v4 $.
record.49.v5 $f wff v33v5 $.
$d v33v5 v33v0 $.
$d v33v4 v33v2 $.
$d v33v4 v33v0 $.
$d v33v3 v33v2 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
record.49.h0 $e |- implies iff v33v3 v33v4 implies implies v33v3 v33v4 v33v5 $.
record.49 $p |- forall v33v0 implies v33v1 forall v33v2 implies iff v33v3 v33v4 v33v5 $=
  record.49.v2 quant_all logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop wff_quant record.49.v0 quant_all logbinopimplies record.49.v2 quant_all logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop
  wff_quant record.49.v1 wff_logbinop wff_quant logbinopimplies logbinopimplies record.49.v4 record.49.v3 wff_logbinop logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop record.49.v2 quant_all logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop
  wff_logbinop wff_quant record.49.v3 record.49.v4 bi1 record.49.v2 logbinopimplies logbinopimplies record.49.v4 record.49.v3 wff_logbinop logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop
  wff_logbinop logbinopimplies logbinopimplies record.49.v5 logbinopimplies record.49.v4 record.49.v3 wff_logbinop wff_logbinop logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop
  logbinopimplies logbinopimplies record.49.v4 record.49.v3 wff_logbinop logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop wff_logbinop record.49.h0 logbinopiff record.49.v4 record.49.v3 wff_logbinop logbinopimplies record.49.v4 record.49.v3 wff_logbinop record.49.v5 ax-2
  ax-mp alpha_2 ax-mp record.49.v0 record.49.v2 quant_all logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop wff_quant logbinopimplies record.49.v2 quant_all logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3
  wff_logbinop wff_logbinop wff_quant record.49.v1 wff_logbinop record.49.v2 quant_all logbinopimplies record.49.v5 logbinopiff record.49.v4 record.49.v3 wff_logbinop wff_logbinop wff_quant record.49.v1 ax-1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.50.v0 $f var v33v0 $.
record.50.v1 $f var v33v1 $.
record.50.v2 $f wff v33v2 $.
record.50.v3 $f wff v33v3 $.
record.50.v4 $f wff v33v4 $.
record.50.v5 $f var v33v5 $.
record.50.v6 $f wff v33v6 $.
record.50.v7 $f wff v33v7 $.
$d v33v7 v33v1 $.
$d v33v7 v33v0 $.
$d v33v6 v33v1 $.
$d v33v6 v33v0 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
record.50.h0 $e |- implies implies v33v3 v33v4 v33v4 $.
record.50.h1 $e |- implies forall v33v5 iff v33v4 implies v33v3 v33v4 implies implies implies implies v33v6 v33v7 iff v33v7 v33v6 iff iff v33v7 v33v6 implies v33v6 v33v7 v33v2 $.
record.50 $p |- forall v33v0 forall v33v1 v33v2 $=
  logbinopimplies logbinopiff logbinopimplies record.50.v7 record.50.v6 wff_logbinop logbinopiff record.50.v6 record.50.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.50.v6 record.50.v7 wff_logbinop logbinopimplies record.50.v7 record.50.v6 wff_logbinop wff_logbinop wff_logbinop
  record.50.v0 quant_all record.50.v1 quant_all record.50.v2 wff_quant wff_quant logbinopimplies logbinopimplies record.50.v7 record.50.v6 wff_logbinop logbinopiff record.50.v6 record.50.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff logbinopimplies record.50.v7 record.50.v6
  wff_logbinop logbinopiff record.50.v6 record.50.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.50.v6 record.50.v7 wff_logbinop logbinopimplies record.50.v7 record.50.v6 wff_logbinop wff_logbinop wff_logbinop record.50.v7 record.50.v6 bi2 logbinopiff record.50.v6
  record.50.v7 wff_logbinop logbinopimplies record.50.v7 record.50.v6 wff_logbinop bi3 ax-mp record.50.v0 logbinopimplies logbinopiff logbinopimplies record.50.v7 record.50.v6 wff_logbinop logbinopiff record.50.v6 record.50.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff
  record.50.v6 record.50.v7 wff_logbinop logbinopimplies record.50.v7 record.50.v6 wff_logbinop wff_logbinop wff_logbinop record.50.v1 quant_all record.50.v2 wff_quant record.50.v1 logbinopimplies logbinopiff logbinopimplies record.50.v7 record.50.v6 wff_logbinop logbinopiff record.50.v6
  record.50.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.50.v6 record.50.v7 wff_logbinop logbinopimplies record.50.v7 record.50.v6 wff_logbinop wff_logbinop wff_logbinop record.50.v2 record.50.v5 quant_all logbinopiff logbinopimplies record.50.v4 record.50.v3 wff_logbinop
  record.50.v4 wff_logbinop wff_quant logbinopimplies record.50.v2 logbinopimplies logbinopiff logbinopimplies record.50.v7 record.50.v6 wff_logbinop logbinopiff record.50.v6 record.50.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.50.v6 record.50.v7 wff_logbinop logbinopimplies
  record.50.v7 record.50.v6 wff_logbinop wff_logbinop wff_logbinop wff_logbinop logbinopimplies record.50.v4 logbinopimplies record.50.v4 record.50.v3 wff_logbinop wff_logbinop record.50.v5 quant_all logbinopiff logbinopimplies record.50.v4 record.50.v3 wff_logbinop record.50.v4 wff_logbinop
  wff_quant record.50.h0 record.50.v5 logbinopimplies record.50.v4 logbinopimplies record.50.v4 record.50.v3 wff_logbinop wff_logbinop logbinopiff logbinopimplies record.50.v4 record.50.v3 wff_logbinop record.50.v4 wff_logbinop logbinopimplies logbinopimplies record.50.v4 record.50.v3 wff_logbinop
  record.50.v4 wff_logbinop logbinopimplies logbinopiff logbinopimplies record.50.v4 record.50.v3 wff_logbinop record.50.v4 wff_logbinop logbinopimplies record.50.v4 logbinopimplies record.50.v4 record.50.v3 wff_logbinop wff_logbinop wff_logbinop record.50.v4 record.50.v3 ax-1 record.50.v4
  logbinopimplies record.50.v4 record.50.v3 wff_logbinop bi3 ax-mp alpha_2 ax-mp record.50.h1 ax-mp alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.51.v0 $f wff v33v0 $.
record.51.v1 $f wff v33v1 $.
record.51.v2 $f wff v33v2 $.
record.51.v3 $f var v33v3 $.
record.51.v4 $f term v33v4 $.
record.51.v5 $f term v33v5 $.
record.51.v6 $f term v33v6 $.
$d v33v6 v33v3 $.
$d v33v5 v33v3 $.
$d v33v4 v33v3 $.
record.51.h0 $e |- v33v2 $.
record.51.h1 $e |- implies forall v33v3 implies sqrtlower v33v4 v33v5 v33v6 and positive v33v6 < * v33v5 v33v5 * v33v4 * v33v6 v33v6 implies v33v2 iff not v33v0 not v33v1 $.
record.51 $p |- implies v33v0 v33v1 $=
  logbinopimplies record.51.v0 wff_not record.51.v1 wff_not wff_logbinop logbinopimplies record.51.v1 record.51.v0 wff_logbinop logbinopiff record.51.v1 wff_not record.51.v0 wff_not wff_logbinop logbinopimplies record.51.v0 wff_not record.51.v1 wff_not wff_logbinop
  record.51.v2 logbinopiff record.51.v1 wff_not record.51.v0 wff_not wff_logbinop record.51.h0 record.51.v3 quant_all logbinopimplies logbinopand record.51.v5 record.51.v5 binop_times tbinop record.51.v4 record.51.v6 record.51.v6 binop_times tbinop binop_times
  tbinop binpred_less_than wff_atom record.51.v6 wff_positive wff_logbinop record.51.v4 record.51.v5 record.51.v6 wff_sqrtlower wff_logbinop wff_quant logbinopimplies logbinopiff record.51.v1 wff_not record.51.v0 wff_not wff_logbinop record.51.v2 wff_logbinop logbinopiff
  logbinopand record.51.v5 record.51.v5 binop_times tbinop record.51.v4 record.51.v6 record.51.v6 binop_times tbinop binop_times tbinop binpred_less_than wff_atom record.51.v6 wff_positive wff_logbinop record.51.v4 record.51.v5 record.51.v6 wff_sqrtlower wff_logbinop
  record.51.v3 quant_all logbinopimplies logbinopand record.51.v5 record.51.v5 binop_times tbinop record.51.v4 record.51.v6 record.51.v6 binop_times tbinop binop_times tbinop binpred_less_than wff_atom record.51.v6 wff_positive wff_logbinop record.51.v4 record.51.v5
  record.51.v6 wff_sqrtlower wff_logbinop wff_quant record.51.v4 record.51.v5 record.51.v6 df-sqrtlower record.51.v3 logbinopiff logbinopand record.51.v5 record.51.v5 binop_times tbinop record.51.v4 record.51.v6 record.51.v6 binop_times tbinop binop_times tbinop
  binpred_less_than wff_atom record.51.v6 wff_positive wff_logbinop record.51.v4 record.51.v5 record.51.v6 wff_sqrtlower wff_logbinop logbinopimplies logbinopand record.51.v5 record.51.v5 binop_times tbinop record.51.v4 record.51.v6 record.51.v6 binop_times tbinop binop_times
  tbinop binpred_less_than wff_atom record.51.v6 wff_positive wff_logbinop record.51.v4 record.51.v5 record.51.v6 wff_sqrtlower wff_logbinop record.51.v4 record.51.v5 record.51.v6 wff_sqrtlower logbinopand record.51.v5 record.51.v5 binop_times tbinop record.51.v4 record.51.v6
  record.51.v6 binop_times tbinop binop_times tbinop binpred_less_than wff_atom record.51.v6 wff_positive wff_logbinop bi1 alpha_2 ax-mp record.51.h1 ax-mp ax-mp record.51.v0 wff_not record.51.v1 wff_not bi2 ax-mp
  record.51.v1 record.51.v0 ax-3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.52.v0 $f var v33v0 $.
record.52.v1 $f var v33v1 $.
record.52.v2 $f wff v33v2 $.
record.52.v3 $f wff v33v3 $.
record.52.v4 $f wff v33v4 $.
record.52.v5 $f var v33v5 $.
record.52.v6 $f wff v33v6 $.
record.52.v7 $f wff v33v7 $.
record.52.v8 $f wff v33v8 $.
record.52.v9 $f var v33v9 $.
$d v33v9 v33v8 $.
$d v33v9 v33v1 $.
$d v33v9 v33v0 $.
$d v33v8 v33v1 $.
$d v33v8 v33v0 $.
$d v33v7 v33v5 $.
$d v33v6 v33v5 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
record.52.h0 $e |- v33v3 $.
record.52.h1 $e |- v33v4 $.
record.52.h2 $e |- implies v33v3 implies v33v3 implies forall v33v5 implies implies implies v33v6 v33v7 iff v33v7 v33v6 iff iff v33v7 v33v6 implies v33v6 v33v7 implies implies v33v8 forall v33v9 v33v4 v33v2 $.
record.52 $p |- forall v33v0 forall v33v1 v33v2 $=
  logbinopimplies record.52.v9 quant_all record.52.v4 wff_quant record.52.v8 wff_logbinop record.52.v0 quant_all record.52.v1 quant_all record.52.v2 wff_quant wff_quant record.52.v9 record.52.v8 record.52.v4 record.52.v4 logbinopimplies record.52.v4 record.52.v8 wff_logbinop
  record.52.h1 record.52.v4 record.52.v8 ax-1 ax-mp alpha_2 record.52.v0 logbinopimplies record.52.v9 quant_all record.52.v4 wff_quant record.52.v8 wff_logbinop record.52.v1 quant_all record.52.v2 wff_quant record.52.v1 logbinopimplies record.52.v9 quant_all
  record.52.v4 wff_quant record.52.v8 wff_logbinop record.52.v2 record.52.v5 quant_all logbinopimplies logbinopiff logbinopimplies record.52.v7 record.52.v6 wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.52.v6 record.52.v7
  wff_logbinop logbinopimplies record.52.v7 record.52.v6 wff_logbinop wff_logbinop wff_logbinop wff_quant logbinopimplies record.52.v2 logbinopimplies record.52.v9 quant_all record.52.v4 wff_quant record.52.v8 wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.52.v7 record.52.v6
  wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop wff_logbinop record.52.v5 quant_all logbinopimplies logbinopiff logbinopimplies record.52.v7 record.52.v6 wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.52.v6
  record.52.v7 wff_logbinop logbinopimplies record.52.v7 record.52.v6 wff_logbinop wff_logbinop wff_logbinop wff_quant record.52.v7 record.52.v6 bi2 record.52.v5 logbinopimplies logbinopimplies record.52.v7 record.52.v6 wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop
  wff_logbinop logbinopimplies logbinopiff logbinopimplies record.52.v7 record.52.v6 wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.52.v6 record.52.v7 wff_logbinop logbinopimplies record.52.v7 record.52.v6 wff_logbinop wff_logbinop
  wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop logbinopimplies record.52.v7 record.52.v6 wff_logbinop bi3 alpha_2 ax-mp record.52.v3 logbinopimplies logbinopimplies record.52.v2 logbinopimplies record.52.v9 quant_all record.52.v4 wff_quant record.52.v8
  wff_logbinop wff_logbinop record.52.v5 quant_all logbinopimplies logbinopiff logbinopimplies record.52.v7 record.52.v6 wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.52.v6 record.52.v7 wff_logbinop logbinopimplies record.52.v7
  record.52.v6 wff_logbinop wff_logbinop wff_logbinop wff_quant wff_logbinop record.52.h0 record.52.v3 logbinopimplies logbinopimplies logbinopimplies record.52.v2 logbinopimplies record.52.v9 quant_all record.52.v4 wff_quant record.52.v8 wff_logbinop wff_logbinop record.52.v5 quant_all
  logbinopimplies logbinopiff logbinopimplies record.52.v7 record.52.v6 wff_logbinop logbinopiff record.52.v6 record.52.v7 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.52.v6 record.52.v7 wff_logbinop logbinopimplies record.52.v7 record.52.v6 wff_logbinop wff_logbinop wff_logbinop
  wff_quant wff_logbinop record.52.v3 wff_logbinop record.52.h0 record.52.h2 ax-mp ax-mp ax-mp alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.53.v0 $f var v33v0 $.
record.53.v1 $f var v33v1 $.
record.53.v2 $f var v33v2 $.
record.53.v3 $f wff v33v3 $.
record.53.v4 $f var v33v4 $.
record.53.v5 $f QUANT v33v5 $.
record.53.v6 $f var v33v6 $.
record.53.v7 $f term v33v7 $.
record.53.v8 $f term v33v8 $.
record.53.v9 $f term v33v9 $.
record.53.v10 $f term v33v10 $.
record.53.v11 $f wff v33v11 $.
record.53.v12 $f wff v33v12 $.
$d v33v10 v33v4 $.
$d v33v10 v33v2 $.
$d v33v10 v33v1 $.
$d v33v10 v33v0 $.
$d v33v9 v33v4 $.
$d v33v9 v33v2 $.
$d v33v9 v33v1 $.
$d v33v9 v33v0 $.
$d v33v8 v33v4 $.
$d v33v8 v33v2 $.
$d v33v8 v33v1 $.
$d v33v8 v33v0 $.
$d v33v7 v33v4 $.
$d v33v7 v33v2 $.
$d v33v7 v33v1 $.
$d v33v7 v33v0 $.
$d v33v6 v33v4 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
$d v33v6 v33v0 $.
$d v33v6 v33v11 $.
$d v33v6 v33v12 $.
$d v33v5 v33v4 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v5 v33v0 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v4 v33v11 $.
$d v33v4 v33v12 $.
record.53.h0 $e |- implies forall v33v4 iff v33v5 v33v6 intneg v33v7 v33v8 v33v9 v33v10 v33v5 v33v6 inteq v33v9 v33v10 v33v8 v33v7 v33v3 $.
record.53 $p |- forall v33v0 forall v33v1 forall v33v2 v33v3 $=
  record.53.v4 quant_all logbinopiff record.53.v6 record.53.v5 record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq wff_quant record.53.v6 record.53.v5 record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_quant wff_logbinop wff_quant record.53.v0
  quant_all record.53.v1 quant_all record.53.v2 quant_all record.53.v3 wff_quant wff_quant wff_quant logbinopimplies logbinopimplies record.53.v11 record.53.v12 wff_logbinop record.53.v11 wff_logbinop record.53.v4 quant_all logbinopiff record.53.v6 record.53.v5 record.53.v9
  record.53.v10 record.53.v8 record.53.v7 wff_inteq wff_quant record.53.v6 record.53.v5 record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_quant wff_logbinop wff_quant record.53.v11 record.53.v12 ax-1 record.53.v4 logbinopimplies logbinopimplies record.53.v11
  record.53.v12 wff_logbinop record.53.v11 wff_logbinop logbinopiff record.53.v6 record.53.v5 record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq wff_quant record.53.v6 record.53.v5 record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_quant wff_logbinop
  record.53.v6 record.53.v5 logbinopimplies logbinopimplies record.53.v11 record.53.v12 wff_logbinop record.53.v11 wff_logbinop record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq logbinopiff record.53.v9 record.53.v10
  record.53.v8 record.53.v7 wff_inteq record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_logbinop logbinopimplies logbinopiff record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_logbinop
  logbinopimplies logbinopimplies record.53.v11 record.53.v12 wff_logbinop record.53.v11 wff_logbinop wff_logbinop record.53.v7 record.53.v8 record.53.v9 record.53.v10 df-intneg logbinopiff record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq record.53.v7 record.53.v8 record.53.v9
  record.53.v10 wff_intneg wff_logbinop logbinopimplies logbinopimplies record.53.v11 record.53.v12 wff_logbinop record.53.v11 wff_logbinop ax-1 ax-mp alpha_1 alpha_2 ax-mp record.53.v0 record.53.v4 quant_all logbinopiff record.53.v6 record.53.v5 record.53.v9
  record.53.v10 record.53.v8 record.53.v7 wff_inteq wff_quant record.53.v6 record.53.v5 record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_quant wff_logbinop wff_quant record.53.v1 quant_all record.53.v2 quant_all record.53.v3 wff_quant wff_quant
  record.53.v1 record.53.v4 quant_all logbinopiff record.53.v6 record.53.v5 record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq wff_quant record.53.v6 record.53.v5 record.53.v7 record.53.v8 record.53.v9 record.53.v10 wff_intneg wff_quant wff_logbinop wff_quant
  record.53.v2 quant_all record.53.v3 wff_quant record.53.v2 record.53.v4 quant_all logbinopiff record.53.v6 record.53.v5 record.53.v9 record.53.v10 record.53.v8 record.53.v7 wff_inteq wff_quant record.53.v6 record.53.v5 record.53.v7 record.53.v8 record.53.v9 record.53.v10
  wff_intneg wff_quant wff_logbinop wff_quant record.53.v3 record.53.h0 alpha_2 alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 $.
record.54.v0 $f wff v33v0 $.
record.54.v1 $f QUANT v33v1 $.
record.54.v2 $f var v33v2 $.
record.54.v3 $f QUANT v33v3 $.
record.54.v4 $f var v33v4 $.
record.54.v5 $f QUANT v33v5 $.
record.54.v6 $f var v33v6 $.
record.54.v7 $f QUANT v33v7 $.
record.54.v8 $f var v33v8 $.
record.54.v9 $f QUANT v33v9 $.
record.54.v10 $f var v33v10 $.
record.54.v11 $f wff v33v11 $.
record.54.v12 $f wff v33v12 $.
record.54.v13 $f wff v33v13 $.
record.54.v14 $f term v33v14 $.
record.54.v15 $f term v33v15 $.
record.54.v16 $f term v33v16 $.
record.54.v17 $f term v33v17 $.
$d v33v10 v33v0 $.
$d v33v8 v33v0 $.
$d v33v6 v33v0 $.
$d v33v4 v33v0 $.
$d v33v2 v33v0 $.
record.54.h0 $e |- v33v13 $.
record.54.h1 $e |- implies iff intneg v33v14 v33v15 v33v16 v33v17 inteq v33v16 v33v17 v33v15 v33v14 implies v33v13 iff v33v11 v33v12 $.
record.54 $p |- implies v33v0 iff v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v12 $=
  record.54.v2 record.54.v1 record.54.v0 record.54.v4 record.54.v3 record.54.v6 record.54.v5 record.54.v8 record.54.v7 record.54.v10 record.54.v9 record.54.v11 wff_quant wff_quant wff_quant wff_quant record.54.v4 record.54.v3 record.54.v6 record.54.v5 record.54.v8 record.54.v7
  record.54.v10 record.54.v9 record.54.v12 wff_quant wff_quant wff_quant wff_quant record.54.v4 record.54.v3 record.54.v0 record.54.v6 record.54.v5 record.54.v8 record.54.v7 record.54.v10 record.54.v9 record.54.v11 wff_quant wff_quant wff_quant record.54.v6 record.54.v5
  record.54.v8 record.54.v7 record.54.v10 record.54.v9 record.54.v12 wff_quant wff_quant wff_quant record.54.v6 record.54.v5 record.54.v0 record.54.v8 record.54.v7 record.54.v10 record.54.v9 record.54.v11 wff_quant wff_quant record.54.v8 record.54.v7 record.54.v10 record.54.v9
  record.54.v12 wff_quant wff_quant record.54.v8 record.54.v7 record.54.v0 record.54.v10 record.54.v9 record.54.v11 wff_quant record.54.v10 record.54.v9 record.54.v12 wff_quant record.54.v10 record.54.v9 record.54.v0 record.54.v11 record.54.v12 logbinopiff record.54.v12 record.54.v11
  wff_logbinop logbinopimplies logbinopiff record.54.v12 record.54.v11 wff_logbinop record.54.v0 wff_logbinop record.54.v13 logbinopiff record.54.v12 record.54.v11 wff_logbinop record.54.h0 logbinopiff record.54.v16 record.54.v17 record.54.v15 record.54.v14 wff_inteq record.54.v14 record.54.v15
  record.54.v16 record.54.v17 wff_intneg wff_logbinop logbinopimplies logbinopiff record.54.v12 record.54.v11 wff_logbinop record.54.v13 wff_logbinop record.54.v14 record.54.v15 record.54.v16 record.54.v17 df-intneg record.54.h1 ax-mp ax-mp logbinopiff record.54.v12 record.54.v11
  wff_logbinop record.54.v0 ax-1 ax-mp alpha_1 alpha_1 alpha_1 alpha_1 alpha_1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.55.v0 $f wff v33v0 $.
record.55.v1 $f wff v33v1 $.
record.55.v2 $f wff v33v2 $.
record.55.v3 $f wff v33v3 $.
record.55.v4 $f wff v33v4 $.
record.55.v5 $f var v33v5 $.
record.55.v6 $f QUANT v33v6 $.
record.55.v7 $f var v33v7 $.
$d v33v7 v33v4 $.
$d v33v7 v33v3 $.
$d v33v7 v33v2 $.
$d v33v7 v33v1 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
record.55.h0 $e |- implies implies iff v33v1 v33v2 implies v33v1 v33v2 iff v33v3 v33v4 $.
record.55.h1 $e |- implies forall v33v5 iff v33v6 v33v7 iff v33v3 v33v4 v33v6 v33v7 implies iff v33v1 v33v2 implies v33v1 v33v2 v33v0 $.
record.55 $p |- v33v0 $=
  record.55.v5 quant_all logbinopiff record.55.v7 record.55.v6 logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_quant record.55.v7 record.55.v6 logbinopiff record.55.v4 record.55.v3 wff_logbinop
  wff_quant wff_logbinop wff_quant record.55.v0 logbinopimplies logbinopiff record.55.v4 record.55.v3 wff_logbinop logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_logbinop record.55.v5 quant_all
  logbinopiff record.55.v7 record.55.v6 logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_quant record.55.v7 record.55.v6 logbinopiff record.55.v4 record.55.v3 wff_logbinop wff_quant wff_logbinop
  wff_quant record.55.h0 record.55.v5 logbinopimplies logbinopiff record.55.v4 record.55.v3 wff_logbinop logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_logbinop logbinopiff record.55.v7 record.55.v6
  logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_quant record.55.v7 record.55.v6 logbinopiff record.55.v4 record.55.v3 wff_logbinop wff_quant wff_logbinop record.55.v7 record.55.v6 logbinopimplies
  logbinopiff record.55.v4 record.55.v3 wff_logbinop logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_logbinop logbinopiff record.55.v4 record.55.v3 wff_logbinop logbinopimplies logbinopimplies record.55.v2
  record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop logbinopiff record.55.v4 record.55.v3 wff_logbinop
  wff_logbinop logbinopimplies logbinopiff logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop logbinopiff record.55.v4 record.55.v3 wff_logbinop wff_logbinop logbinopimplies logbinopiff record.55.v4 record.55.v3
  wff_logbinop logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop
  wff_logbinop logbinopimplies logbinopimplies logbinopimplies record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop logbinopiff record.55.v4 record.55.v3 wff_logbinop wff_logbinop record.55.v1 record.55.v2 bi1 logbinopimplies logbinopimplies
  record.55.v2 record.55.v1 wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop logbinopiff record.55.v4 record.55.v3 wff_logbinop ax-1 ax-mp logbinopiff record.55.v4 record.55.v3 wff_logbinop logbinopimplies logbinopimplies record.55.v2 record.55.v1
  wff_logbinop logbinopiff record.55.v2 record.55.v1 wff_logbinop wff_logbinop bi3 ax-mp alpha_1 alpha_2 ax-mp record.55.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.56.v0 $f wff v33v0 $.
record.56.v1 $f wff v33v1 $.
record.56.v2 $f var v33v2 $.
record.56.v3 $f wff v33v3 $.
record.56.v4 $f wff v33v4 $.
record.56.v5 $f var v33v5 $.
record.56.v6 $f wff v33v6 $.
record.56.v7 $f var v33v7 $.
record.56.v8 $f var v33v8 $.
$d v33v8 v33v3 $.
$d v33v8 v33v2 $.
$d v33v7 v33v3 $.
$d v33v7 v33v2 $.
$d v33v6 v33v5 $.
$d v33v6 v33v2 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v2 v33v1 $.
record.56.h0 $e |- v33v1 $.
record.56.h1 $e |- implies forall v33v2 v33v3 v33v4 $.
record.56.h2 $e |- implies forall v33v5 implies v33v6 v33v1 v33v3 $.
record.56.h3 $e |- implies forall v33v7 forall v33v8 v33v4 v33v0 $.
record.56 $p |- v33v0 $=
  record.56.v7 quant_all record.56.v8 quant_all record.56.v4 wff_quant wff_quant record.56.v0 record.56.v2 quant_all record.56.v3 wff_quant record.56.v7 quant_all record.56.v8 quant_all record.56.v4 wff_quant wff_quant record.56.v5 quant_all logbinopimplies
  record.56.v1 record.56.v6 wff_logbinop wff_quant record.56.v2 quant_all record.56.v3 wff_quant record.56.v1 record.56.v5 quant_all logbinopimplies record.56.v1 record.56.v6 wff_logbinop wff_quant record.56.h0 record.56.v5 record.56.v1 logbinopimplies record.56.v1 record.56.v6
  wff_logbinop record.56.v1 record.56.v6 ax-1 alpha_2 ax-mp record.56.v2 record.56.v5 quant_all logbinopimplies record.56.v1 record.56.v6 wff_logbinop wff_quant record.56.v3 record.56.h2 alpha_2 ax-mp record.56.v7 record.56.v2 quant_all record.56.v3
  wff_quant record.56.v8 quant_all record.56.v4 wff_quant record.56.v8 record.56.v2 quant_all record.56.v3 wff_quant record.56.v4 record.56.h1 alpha_2 alpha_2 ax-mp record.56.h3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.57.v0 $f wff v33v0 $.
record.57.v1 $f wff v33v1 $.
record.57.v2 $f wff v33v2 $.
record.57.v3 $f var v33v3 $.
record.57.v4 $f wff v33v4 $.
record.57.v5 $f var v33v5 $.
record.57.v6 $f wff v33v6 $.
$d v33v6 v33v3 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v3 v33v2 $.
$d v33v3 v33v1 $.
record.57.h0 $e |- implies not v33v1 not v33v2 $.
record.57.h1 $e |- implies forall v33v3 v33v4 v33v0 $.
record.57.h2 $e |- implies forall v33v5 implies v33v6 implies v33v2 v33v1 v33v4 $.
record.57 $p |- v33v0 $=
  record.57.v3 quant_all record.57.v4 wff_quant record.57.v0 record.57.v5 quant_all logbinopimplies logbinopimplies record.57.v1 record.57.v2 wff_logbinop record.57.v6 wff_logbinop wff_quant record.57.v3 quant_all record.57.v4 wff_quant logbinopimplies record.57.v1 record.57.v2
  wff_logbinop record.57.v5 quant_all logbinopimplies logbinopimplies record.57.v1 record.57.v2 wff_logbinop record.57.v6 wff_logbinop wff_quant logbinopimplies record.57.v2 wff_not record.57.v1 wff_not wff_logbinop logbinopimplies record.57.v1 record.57.v2 wff_logbinop record.57.h0
  record.57.v1 record.57.v2 ax-3 ax-mp record.57.v5 logbinopimplies record.57.v1 record.57.v2 wff_logbinop logbinopimplies logbinopimplies record.57.v1 record.57.v2 wff_logbinop record.57.v6 wff_logbinop logbinopimplies record.57.v1 record.57.v2 wff_logbinop record.57.v6 ax-1
  alpha_2 ax-mp record.57.v3 record.57.v5 quant_all logbinopimplies logbinopimplies record.57.v1 record.57.v2 wff_logbinop record.57.v6 wff_logbinop wff_quant record.57.v4 record.57.h2 alpha_2 ax-mp record.57.h1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.58.v0 $f var v33v0 $.
record.58.v1 $f var v33v1 $.
record.58.v2 $f term v33v2 $.
record.58.v3 $f term v33v3 $.
record.58.v4 $f term v33v4 $.
record.58.v5 $f wff v33v5 $.
record.58.v6 $f var v33v6 $.
record.58.v7 $f wff v33v7 $.
record.58.v8 $f wff v33v8 $.
record.58.v9 $f var v33v9 $.
record.58.v10 $f wff v33v10 $.
$d v33v10 v33v9 $.
$d v33v9 v33v5 $.
$d v33v8 v33v6 $.
$d v33v7 v33v6 $.
$d v33v4 v33v1 $.
$d v33v4 v33v0 $.
$d v33v3 v33v1 $.
$d v33v3 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
record.58.h0 $e |- v33v5 $.
record.58.h1 $e |- implies forall v33v6 implies v33v7 v33v8 implies forall v33v9 implies v33v10 v33v5 and le v33v2 v33v3 le v33v3 v33v4 $.
record.58.h2 $e |- iff v33v7 v33v8 $.
record.58 $p |- forall v33v0 forall v33v1 between v33v2 v33v3 v33v4 $=
  logbinopand record.58.v3 record.58.v4 wff_le record.58.v2 record.58.v3 wff_le wff_logbinop record.58.v0 quant_all record.58.v1 quant_all record.58.v2 record.58.v3 record.58.v4 wff_between wff_quant wff_quant record.58.v9 quant_all logbinopimplies record.58.v5
  record.58.v10 wff_logbinop wff_quant logbinopand record.58.v3 record.58.v4 wff_le record.58.v2 record.58.v3 wff_le wff_logbinop record.58.v5 record.58.v9 quant_all logbinopimplies record.58.v5 record.58.v10 wff_logbinop wff_quant record.58.h0 record.58.v9 record.58.v5
  logbinopimplies record.58.v5 record.58.v10 wff_logbinop record.58.v5 record.58.v10 ax-1 alpha_2 ax-mp record.58.v6 quant_all logbinopimplies record.58.v8 record.58.v7 wff_logbinop wff_quant logbinopimplies logbinopand record.58.v3 record.58.v4 wff_le record.58.v2
  record.58.v3 wff_le wff_logbinop record.58.v9 quant_all logbinopimplies record.58.v5 record.58.v10 wff_logbinop wff_quant wff_logbinop logbinopiff record.58.v8 record.58.v7 wff_logbinop record.58.v6 quant_all logbinopimplies record.58.v8 record.58.v7 wff_logbinop wff_quant
  record.58.h2 record.58.v6 logbinopiff record.58.v8 record.58.v7 wff_logbinop logbinopimplies record.58.v8 record.58.v7 wff_logbinop record.58.v7 record.58.v8 bi1 alpha_2 ax-mp record.58.h1 ax-mp ax-mp record.58.v0 logbinopand record.58.v3 record.58.v4
  wff_le record.58.v2 record.58.v3 wff_le wff_logbinop record.58.v1 quant_all record.58.v2 record.58.v3 record.58.v4 wff_between wff_quant record.58.v1 logbinopand record.58.v3 record.58.v4 wff_le record.58.v2 record.58.v3 wff_le wff_logbinop record.58.v2
  record.58.v3 record.58.v4 wff_between logbinopiff logbinopand record.58.v3 record.58.v4 wff_le record.58.v2 record.58.v3 wff_le wff_logbinop record.58.v2 record.58.v3 record.58.v4 wff_between wff_logbinop logbinopimplies record.58.v2 record.58.v3 record.58.v4 wff_between
  logbinopand record.58.v3 record.58.v4 wff_le record.58.v2 record.58.v3 wff_le wff_logbinop wff_logbinop record.58.v2 record.58.v3 record.58.v4 df-between record.58.v2 record.58.v3 record.58.v4 wff_between logbinopand record.58.v3 record.58.v4 wff_le record.58.v2
  record.58.v3 wff_le wff_logbinop bi2 ax-mp alpha_2 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.59.v0 $f wff v33v0 $.
record.59.v1 $f var v33v1 $.
record.59.v2 $f var v33v2 $.
record.59.v3 $f wff v33v3 $.
record.59.v4 $f wff v33v4 $.
record.59.v5 $f wff v33v5 $.
record.59.v6 $f var v33v6 $.
record.59.v7 $f var v33v7 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v7 v33v2 $.
$d v33v7 v33v1 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v6 v33v2 $.
$d v33v6 v33v1 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v4 v33v2 $.
$d v33v4 v33v1 $.
record.59 $p |- implies v33v0 forall v33v1 forall v33v2 implies v33v3 implies implies not v33v4 not v33v5 forall v33v6 forall v33v7 implies v33v5 v33v4 $=
  record.59.v1 quant_all record.59.v2 quant_all logbinopimplies logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop
  wff_logbinop record.59.v3 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v1 quant_all record.59.v2 quant_all logbinopimplies logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant
  logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v3 wff_logbinop wff_quant wff_quant record.59.v0 wff_logbinop logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop
  wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v1 quant_all record.59.v2 quant_all logbinopimplies logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5
  wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v3 wff_logbinop wff_quant wff_quant record.59.v6 logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop record.59.v7
  quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant record.59.v7 logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop logbinopimplies record.59.v4 record.59.v5 wff_logbinop record.59.v4 record.59.v5 ax-3 alpha_2 alpha_2
  record.59.v1 logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v2 quant_all logbinopimplies
  logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v3 wff_logbinop wff_quant record.59.v2
  logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.59.v6 quant_all
  record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v3 wff_logbinop logbinopimplies record.59.v6 quant_all record.59.v7 quant_all
  logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v3 ax-1 alpha_2 alpha_2 ax-mp record.59.v1 quant_all record.59.v2 quant_all
  logbinopimplies logbinopimplies record.59.v6 quant_all record.59.v7 quant_all logbinopimplies record.59.v4 record.59.v5 wff_logbinop wff_quant wff_quant logbinopimplies record.59.v5 wff_not record.59.v4 wff_not wff_logbinop wff_logbinop record.59.v3 wff_logbinop wff_quant
  wff_quant record.59.v0 ax-1 ax-mp
$.
$}
