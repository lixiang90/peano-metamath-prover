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
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.0.v0 $f term v33v0 $.
record.0.v1 $f term v33v1 $.
record.0.v2 $f term v33v2 $.
record.0.v3 $f term v33v3 $.
record.0.v4 $f term v33v4 $.
record.0.v5 $f term v33v5 $.
record.0 $p |- iff and positive v33v0 and positive v33v1 intle * v33v2 v33v1 * v33v3 v33v1 * v33v4 v33v0 * v33v5 v33v0 qle v33v2 v33v3 v33v0 v33v4 v33v5 v33v1 $=
  logbinopimplies logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive
  wff_logbinop record.0.v0 wff_positive wff_logbinop record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle wff_logbinop logbinopiff record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle logbinopand logbinopand
  record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive
  wff_logbinop wff_logbinop logbinopiff logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle
  record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle wff_logbinop logbinopimplies logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3
  record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop record.0.v2 record.0.v3 record.0.v0 record.0.v4
  record.0.v5 record.0.v1 wff_qle wff_logbinop record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 df-qle record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle logbinopand logbinopand record.0.v2 record.0.v1
  binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop bi1
  ax-mp logbinopimplies record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times
  tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopiff record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle
  logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop
  record.0.v0 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times
  tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle wff_logbinop wff_logbinop logbinopiff logbinopand logbinopand record.0.v2 record.0.v1
  binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop record.0.v2
  record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle wff_logbinop logbinopimplies record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3
  record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop wff_logbinop record.0.v2 record.0.v3 record.0.v0
  record.0.v4 record.0.v5 record.0.v1 df-qle record.0.v2 record.0.v3 record.0.v0 record.0.v4 record.0.v5 record.0.v1 wff_qle logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop record.0.v3 record.0.v1 binop_times tbinop record.0.v4
  record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop bi2 ax-mp logbinopand logbinopand record.0.v2 record.0.v1 binop_times tbinop
  record.0.v3 record.0.v1 binop_times tbinop record.0.v4 record.0.v0 binop_times tbinop record.0.v5 record.0.v0 binop_times tbinop wff_intle record.0.v1 wff_positive wff_logbinop record.0.v0 wff_positive wff_logbinop record.0.v2 record.0.v3 record.0.v0
  record.0.v4 record.0.v5 record.0.v1 wff_qle bi3 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.1.v0 $f var v33v0 $.
record.1.v1 $f wff v33v1 $.
record.1.v2 $f wff v33v2 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.1.h0 $e |- iff v33v1 v33v2 $.
record.1 $p |- forall v33v0 implies v33v1 v33v2 $=
  logbinopiff record.1.v2 record.1.v1 wff_logbinop record.1.v0 quant_all logbinopimplies record.1.v2 record.1.v1 wff_logbinop wff_quant record.1.h0 record.1.v0 logbinopiff record.1.v2 record.1.v1 wff_logbinop logbinopimplies record.1.v2 record.1.v1 wff_logbinop record.1.v1
  record.1.v2 bi1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.2.v0 $f var v33v0 $.
record.2.v1 $f QUANT v33v1 $.
record.2.v2 $f var v33v2 $.
record.2.v3 $f QUANT v33v3 $.
record.2.v4 $f var v33v4 $.
record.2.v5 $f term v33v5 $.
record.2.v6 $f term v33v6 $.
record.2.v7 $f term v33v7 $.
record.2.v8 $f term v33v8 $.
record.2.v9 $f term v33v9 $.
record.2.v10 $f term v33v10 $.
record.2.v11 $f wff v33v11 $.
record.2.v12 $f wff v33v12 $.
$d v33v10 v33v0 $.
$d v33v9 v33v0 $.
$d v33v8 v33v0 $.
$d v33v7 v33v0 $.
$d v33v6 v33v0 $.
$d v33v5 v33v0 $.
$d v33v4 v33v0 $.
$d v33v4 v33v11 $.
$d v33v4 v33v12 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v2 v33v11 $.
$d v33v2 v33v12 $.
$d v33v1 v33v0 $.
record.2 $p |- forall v33v0 implies v33v1 v33v2 v33v3 v33v4 and positive v33v5 and positive v33v6 intle * v33v7 v33v6 * v33v8 v33v6 * v33v9 v33v5 * v33v10 v33v5 v33v1 v33v2 v33v3 v33v4 qle v33v7 v33v8 v33v5 v33v9 v33v10 v33v6 $=
  record.2.v0 record.2.v2 record.2.v1 record.2.v4 record.2.v3 logbinopand logbinopand record.2.v7 record.2.v6 binop_times tbinop record.2.v8 record.2.v6 binop_times tbinop record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times
  tbinop wff_intle record.2.v6 wff_positive wff_logbinop record.2.v5 wff_positive wff_logbinop wff_quant wff_quant record.2.v2 record.2.v1 record.2.v4 record.2.v3 record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle wff_quant
  wff_quant logbinopimplies logbinopimplies record.2.v11 record.2.v12 wff_logbinop record.2.v11 wff_logbinop logbinopiff record.2.v2 record.2.v1 record.2.v4 record.2.v3 record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle wff_quant wff_quant
  record.2.v2 record.2.v1 record.2.v4 record.2.v3 logbinopand logbinopand record.2.v7 record.2.v6 binop_times tbinop record.2.v8 record.2.v6 binop_times tbinop record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times tbinop
  wff_intle record.2.v6 wff_positive wff_logbinop record.2.v5 wff_positive wff_logbinop wff_quant wff_quant wff_logbinop record.2.v11 record.2.v12 ax-1 record.2.v2 record.2.v1 logbinopimplies logbinopimplies record.2.v11 record.2.v12 wff_logbinop record.2.v11 wff_logbinop
  record.2.v4 record.2.v3 logbinopand logbinopand record.2.v7 record.2.v6 binop_times tbinop record.2.v8 record.2.v6 binop_times tbinop record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times tbinop wff_intle record.2.v6
  wff_positive wff_logbinop record.2.v5 wff_positive wff_logbinop wff_quant record.2.v4 record.2.v3 record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle wff_quant record.2.v4 record.2.v3 logbinopimplies logbinopimplies record.2.v11 record.2.v12
  wff_logbinop record.2.v11 wff_logbinop logbinopand logbinopand record.2.v7 record.2.v6 binop_times tbinop record.2.v8 record.2.v6 binop_times tbinop record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times tbinop wff_intle
  record.2.v6 wff_positive wff_logbinop record.2.v5 wff_positive wff_logbinop record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle logbinopiff record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle logbinopand
  logbinopand record.2.v7 record.2.v6 binop_times tbinop record.2.v8 record.2.v6 binop_times tbinop record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times tbinop wff_intle record.2.v6 wff_positive wff_logbinop record.2.v5
  wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopiff record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle logbinopand logbinopand record.2.v7 record.2.v6 binop_times tbinop record.2.v8 record.2.v6 binop_times tbinop
  record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times tbinop wff_intle record.2.v6 wff_positive wff_logbinop record.2.v5 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.2.v11 record.2.v12 wff_logbinop record.2.v11
  wff_logbinop wff_logbinop record.2.v5 record.2.v6 record.2.v7 record.2.v8 record.2.v9 record.2.v10 record.0 logbinopiff record.2.v7 record.2.v8 record.2.v5 record.2.v9 record.2.v10 record.2.v6 wff_qle logbinopand logbinopand record.2.v7 record.2.v6 binop_times
  tbinop record.2.v8 record.2.v6 binop_times tbinop record.2.v9 record.2.v5 binop_times tbinop record.2.v10 record.2.v5 binop_times tbinop wff_intle record.2.v6 wff_positive wff_logbinop record.2.v5 wff_positive wff_logbinop wff_logbinop logbinopimplies
  logbinopimplies record.2.v11 record.2.v12 wff_logbinop record.2.v11 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 ax-mp record.1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 $.
record.3.v0 $f var v33v0 $.
record.3.v1 $f QUANT v33v1 $.
record.3.v2 $f var v33v2 $.
record.3.v3 $f QUANT v33v3 $.
record.3.v4 $f var v33v4 $.
record.3.v5 $f term v33v5 $.
record.3.v6 $f term v33v6 $.
record.3.v7 $f term v33v7 $.
record.3.v8 $f term v33v8 $.
record.3.v9 $f term v33v9 $.
record.3.v10 $f term v33v10 $.
record.3.v11 $f wff v33v11 $.
record.3.v12 $f wff v33v12 $.
$d v33v10 v33v0 $.
$d v33v9 v33v0 $.
$d v33v8 v33v0 $.
$d v33v7 v33v0 $.
$d v33v6 v33v0 $.
$d v33v5 v33v0 $.
$d v33v4 v33v0 $.
$d v33v4 v33v11 $.
$d v33v4 v33v12 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v2 v33v11 $.
$d v33v2 v33v12 $.
$d v33v1 v33v0 $.
record.3 $p |- forall v33v0 implies v33v1 v33v2 v33v3 v33v4 and positive v33v5 and positive v33v6 intle * v33v7 v33v6 * v33v8 v33v6 * v33v9 v33v5 * v33v10 v33v5 v33v1 v33v2 v33v3 v33v4 qle v33v7 v33v8 v33v5 v33v9 v33v10 v33v6 $=
  logbinopiff record.3.v2 record.3.v1 record.3.v4 record.3.v3 record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant wff_quant record.3.v2 record.3.v1 record.3.v4 record.3.v3 logbinopand logbinopand record.3.v7 record.3.v6
  binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_quant
  wff_quant wff_logbinop record.3.v0 quant_all logbinopimplies record.3.v2 record.3.v1 record.3.v4 record.3.v3 record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant wff_quant record.3.v2 record.3.v1 record.3.v4 record.3.v3
  logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop
  record.3.v5 wff_positive wff_logbinop wff_quant wff_quant wff_logbinop wff_quant logbinopimplies logbinopimplies record.3.v11 record.3.v12 wff_logbinop record.3.v11 wff_logbinop logbinopiff record.3.v2 record.3.v1 record.3.v4 record.3.v3 record.3.v7 record.3.v8 record.3.v5
  record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant wff_quant record.3.v2 record.3.v1 record.3.v4 record.3.v3 logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5
  binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_quant wff_quant wff_logbinop record.3.v11 record.3.v12 ax-1 record.3.v2 record.3.v1 logbinopimplies
  logbinopimplies record.3.v11 record.3.v12 wff_logbinop record.3.v11 wff_logbinop record.3.v4 record.3.v3 logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop
  record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_quant record.3.v4 record.3.v3 record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant
  record.3.v4 record.3.v3 logbinopimplies logbinopimplies record.3.v11 record.3.v12 wff_logbinop record.3.v11 wff_logbinop logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times
  tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopiff record.3.v7 record.3.v8
  record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times
  tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopiff record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7 record.3.v6
  binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop
  logbinopimplies logbinopimplies record.3.v11 record.3.v12 wff_logbinop record.3.v11 wff_logbinop wff_logbinop logbinopimplies logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times
  tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_logbinop logbinopiff record.3.v7
  record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5
  binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop logbinopiff logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9
  record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_logbinop
  logbinopimplies logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive
  wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 df-qle record.3.v7 record.3.v8 record.3.v5
  record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop
  wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop bi1 ax-mp logbinopimplies record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times
  tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop logbinopimplies
  logbinopiff record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop
  record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times
  tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6
  wff_qle wff_logbinop wff_logbinop logbinopiff logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop
  wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_logbinop logbinopimplies record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6
  wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive
  wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 df-qle record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle logbinopand logbinopand record.3.v7
  record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop
  bi2 ax-mp logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6
  wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle bi3 ax-mp ax-mp logbinopiff record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6
  wff_qle logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive
  wff_logbinop record.3.v5 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopimplies record.3.v11 record.3.v12 wff_logbinop record.3.v11 wff_logbinop ax-1 ax-mp alpha_1 alpha_1 ax-mp record.3.v0 logbinopiff record.3.v2 record.3.v1 record.3.v4
  record.3.v3 record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant wff_quant record.3.v2 record.3.v1 record.3.v4 record.3.v3 logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6
  binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_quant wff_quant wff_logbinop logbinopimplies record.3.v2
  record.3.v1 record.3.v4 record.3.v3 record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant wff_quant record.3.v2 record.3.v1 record.3.v4 record.3.v3 logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop
  record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_quant wff_quant wff_logbinop
  record.3.v2 record.3.v1 record.3.v4 record.3.v3 logbinopand logbinopand record.3.v7 record.3.v6 binop_times tbinop record.3.v8 record.3.v6 binop_times tbinop record.3.v9 record.3.v5 binop_times tbinop record.3.v10 record.3.v5 binop_times tbinop
  wff_intle record.3.v6 wff_positive wff_logbinop record.3.v5 wff_positive wff_logbinop wff_quant wff_quant record.3.v2 record.3.v1 record.3.v4 record.3.v3 record.3.v7 record.3.v8 record.3.v5 record.3.v9 record.3.v10 record.3.v6 wff_qle wff_quant wff_quant
  bi1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.4.v0 $f var v33v0 $.
record.4.v1 $f wff v33v1 $.
record.4.v2 $f wff v33v2 $.
$d v33v2 v33v0 $.
record.4.h0 $e |- v33v2 $.
record.4.h1 $e |- implies v33v2 v33v1 $.
record.4 $p |- forall v33v0 v33v1 $=
  record.4.v2 record.4.v0 quant_all record.4.v1 wff_quant record.4.h0 record.4.v0 record.4.v2 record.4.v1 record.4.h1 alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.5.v0 $f wff v33v0 $.
record.5.v1 $f var v33v1 $.
record.5.v2 $f wff v33v2 $.
$d v33v1 v33v0 $.
record.5 $p |- implies v33v0 forall v33v1 implies v33v2 v33v0 $=
  record.5.v1 record.5.v0 logbinopimplies record.5.v0 record.5.v2 wff_logbinop record.5.v0 record.5.v2 ax-1 alpha_2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 $.
record.6.v0 $f var v33v0 $.
record.6.v1 $f wff v33v1 $.
record.6.v2 $f wff v33v2 $.
record.6.v3 $f wff v33v3 $.
record.6.v4 $f var v33v4 $.
record.6.v5 $f wff v33v5 $.
record.6.v6 $f var v33v6 $.
record.6.v7 $f var v33v7 $.
record.6.v8 $f term v33v8 $.
record.6.v9 $f term v33v9 $.
record.6.v10 $f term v33v10 $.
record.6.v11 $f term v33v11 $.
record.6.v12 $f term v33v12 $.
record.6.v13 $f term v33v13 $.
$d v33v13 v33v7 $.
$d v33v13 v33v0 $.
$d v33v12 v33v7 $.
$d v33v12 v33v0 $.
$d v33v11 v33v7 $.
$d v33v11 v33v0 $.
$d v33v10 v33v7 $.
$d v33v10 v33v0 $.
$d v33v9 v33v7 $.
$d v33v9 v33v0 $.
$d v33v8 v33v7 $.
$d v33v8 v33v0 $.
$d v33v7 v33v0 $.
$d v33v6 v33v4 $.
$d v33v6 v33v2 $.
$d v33v4 v33v3 $.
record.6.h0 $e |- v33v2 $.
record.6.h1 $e |- implies v33v2 v33v3 $.
record.6.h2 $e |- implies forall v33v4 implies v33v5 forall v33v6 v33v3 implies forall v33v7 implies and positive v33v8 and positive v33v9 intle * v33v10 v33v9 * v33v11 v33v9 * v33v12 v33v8 * v33v13 v33v8 qle v33v10 v33v11 v33v8 v33v12 v33v13 v33v9 v33v1 $.
record.6 $p |- forall v33v0 v33v1 $=
  record.6.v7 quant_all logbinopimplies record.6.v10 record.6.v11 record.6.v8 record.6.v12 record.6.v13 record.6.v9 wff_qle logbinopand logbinopand record.6.v10 record.6.v9 binop_times tbinop record.6.v11 record.6.v9 binop_times tbinop record.6.v12 record.6.v8
  binop_times tbinop record.6.v13 record.6.v8 binop_times tbinop wff_intle record.6.v9 wff_positive wff_logbinop record.6.v8 wff_positive wff_logbinop wff_logbinop wff_quant record.6.v0 quant_all record.6.v1 wff_quant record.6.v7 logbinopand logbinopand
  record.6.v10 record.6.v9 binop_times tbinop record.6.v11 record.6.v9 binop_times tbinop record.6.v12 record.6.v8 binop_times tbinop record.6.v13 record.6.v8 binop_times tbinop wff_intle record.6.v9 wff_positive wff_logbinop record.6.v8 wff_positive
  wff_logbinop record.6.v10 record.6.v11 record.6.v8 record.6.v12 record.6.v13 record.6.v9 wff_qle record.6.v8 record.6.v9 record.6.v10 record.6.v11 record.6.v12 record.6.v13 record.0 record.1 record.6.v0 record.6.v7 quant_all logbinopimplies record.6.v10 record.6.v11
  record.6.v8 record.6.v12 record.6.v13 record.6.v9 wff_qle logbinopand logbinopand record.6.v10 record.6.v9 binop_times tbinop record.6.v11 record.6.v9 binop_times tbinop record.6.v12 record.6.v8 binop_times tbinop record.6.v13 record.6.v8 binop_times
  tbinop wff_intle record.6.v9 wff_positive wff_logbinop record.6.v8 wff_positive wff_logbinop wff_logbinop wff_quant record.6.v1 record.6.v4 quant_all logbinopimplies record.6.v6 quant_all record.6.v3 wff_quant record.6.v5 wff_logbinop wff_quant logbinopimplies
  record.6.v1 record.6.v7 quant_all logbinopimplies record.6.v10 record.6.v11 record.6.v8 record.6.v12 record.6.v13 record.6.v9 wff_qle logbinopand logbinopand record.6.v10 record.6.v9 binop_times tbinop record.6.v11 record.6.v9 binop_times tbinop record.6.v12
  record.6.v8 binop_times tbinop record.6.v13 record.6.v8 binop_times tbinop wff_intle record.6.v9 wff_positive wff_logbinop record.6.v8 wff_positive wff_logbinop wff_logbinop wff_quant wff_logbinop record.6.v6 quant_all record.6.v3 wff_quant record.6.v4
  quant_all logbinopimplies record.6.v6 quant_all record.6.v3 wff_quant record.6.v5 wff_logbinop wff_quant record.6.v6 record.6.v3 record.6.v2 record.6.h0 record.6.h1 record.4 record.6.v6 quant_all record.6.v3 wff_quant record.6.v4 record.6.v5 record.5
  ax-mp record.6.h2 ax-mp alpha_2 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 $.
record.7.v0 $f var v33v0 $.
record.7.v1 $f wff v33v1 $.
record.7.v2 $f wff v33v2 $.
record.7.v3 $f wff v33v3 $.
record.7.v4 $f var v33v4 $.
record.7.v5 $f wff v33v5 $.
record.7.v6 $f var v33v6 $.
record.7.v7 $f var v33v7 $.
record.7.v8 $f term v33v8 $.
record.7.v9 $f term v33v9 $.
record.7.v10 $f term v33v10 $.
record.7.v11 $f term v33v11 $.
record.7.v12 $f term v33v12 $.
record.7.v13 $f term v33v13 $.
$d v33v13 v33v7 $.
$d v33v13 v33v0 $.
$d v33v12 v33v7 $.
$d v33v12 v33v0 $.
$d v33v11 v33v7 $.
$d v33v11 v33v0 $.
$d v33v10 v33v7 $.
$d v33v10 v33v0 $.
$d v33v9 v33v7 $.
$d v33v9 v33v0 $.
$d v33v8 v33v7 $.
$d v33v8 v33v0 $.
$d v33v7 v33v0 $.
$d v33v6 v33v4 $.
$d v33v6 v33v2 $.
$d v33v4 v33v3 $.
record.7.h0 $e |- v33v2 $.
record.7.h1 $e |- implies v33v2 v33v3 $.
record.7.h2 $e |- implies forall v33v4 implies v33v5 forall v33v6 v33v3 implies forall v33v7 implies and positive v33v8 and positive v33v9 intle * v33v10 v33v9 * v33v11 v33v9 * v33v12 v33v8 * v33v13 v33v8 qle v33v10 v33v11 v33v8 v33v12 v33v13 v33v9 v33v1 $.
record.7 $p |- forall v33v0 v33v1 $=
  record.7.v7 quant_all logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8
  binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop wff_quant record.7.v0 quant_all record.7.v1 wff_quant logbinopiff record.7.v10 record.7.v11
  record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times
  tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop record.7.v7 quant_all logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10
  record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop
  wff_logbinop wff_quant logbinopimplies logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle
  record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle wff_logbinop logbinopiff record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle
  logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop
  record.7.v8 wff_positive wff_logbinop wff_logbinop logbinopiff logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times
  tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle wff_logbinop logbinopimplies logbinopand logbinopand record.7.v10 record.7.v9 binop_times
  tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop record.7.v10 record.7.v11
  record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle wff_logbinop record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 df-qle record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand
  record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive
  wff_logbinop bi1 ax-mp logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12
  record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopiff record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13
  record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9
  wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop logbinopimplies logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13
  record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle wff_logbinop wff_logbinop logbinopiff logbinopand logbinopand
  record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive
  wff_logbinop record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle wff_logbinop logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times
  tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop record.7.v10
  record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 df-qle record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times
  tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop bi2 ax-mp logbinopand logbinopand record.7.v10 record.7.v9
  binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop record.7.v10
  record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle bi3 ax-mp ax-mp record.7.v7 logbinopiff record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9
  binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop
  logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop
  record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop
  record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle
  bi1 alpha_2 ax-mp record.7.v0 record.7.v7 quant_all logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9
  binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive wff_logbinop wff_logbinop wff_quant record.7.v1 record.7.v4 quant_all
  logbinopimplies record.7.v6 quant_all record.7.v3 wff_quant record.7.v5 wff_logbinop wff_quant logbinopimplies record.7.v1 record.7.v7 quant_all logbinopimplies record.7.v10 record.7.v11 record.7.v8 record.7.v12 record.7.v13 record.7.v9 wff_qle logbinopand logbinopand
  record.7.v10 record.7.v9 binop_times tbinop record.7.v11 record.7.v9 binop_times tbinop record.7.v12 record.7.v8 binop_times tbinop record.7.v13 record.7.v8 binop_times tbinop wff_intle record.7.v9 wff_positive wff_logbinop record.7.v8 wff_positive
  wff_logbinop wff_logbinop wff_quant wff_logbinop record.7.v6 quant_all record.7.v3 wff_quant record.7.v4 quant_all logbinopimplies record.7.v6 quant_all record.7.v3 wff_quant record.7.v5 wff_logbinop wff_quant record.7.v2 record.7.v6 quant_all record.7.v3
  wff_quant record.7.h0 record.7.v6 record.7.v2 record.7.v3 record.7.h1 alpha_2 ax-mp record.7.v4 record.7.v6 quant_all record.7.v3 wff_quant logbinopimplies record.7.v6 quant_all record.7.v3 wff_quant record.7.v5 wff_logbinop record.7.v6 quant_all
  record.7.v3 wff_quant record.7.v5 ax-1 alpha_2 ax-mp record.7.h2 ax-mp alpha_2 ax-mp
$.
$}
