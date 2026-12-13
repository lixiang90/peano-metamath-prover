$( PA+ reuse experiment. The 32 exposed lemmas are listed in values.json. $)
$c * + 0 < = BINOP BINPRED LOGBINOP QUANT S abundantnumber and arithsum arithterm beta between binomial composite congruent coprime cube deficientnumber divides divisorcount divisorsum eulerphi even exists factorial fermatnumber fibonacci forall gcdrel ge geomseries geomterm gt iff implies intabs intadd inteq intle intlt intmul intneg lcmrel le licertlower licertlowerstep licertupper licertupperstep lilower liupper lnlower lnqlower lnqupper lnupper logsum logsumstep logtail logterm maxrel mersenne minrel multiplicativeorder natdiff natminusrootle natne not nthrootexact nthrootlower nthrootupper or pellsolution perfectnumber perfectpower pntat positive pow prime primecount properdivides pythagorean qabs qadd qeq qle qlt qmul qneg quadraticresidue qvalid ratabsle ratabslt ratadd ratbetween ratle ratlt ratminusnatrootle ratsub remainder rhat seqat seqprod seqsum sqrtinterval sqrtlower sqrtupper square squarefree statement sumfoursquares sumtwosquares term valuation var wff |- $.
${ $( The next set of axioms will give the inductive definition of terms. We will be using Polish notation in our formal development of the syntax of PA. $) $v s t u s0 s1 t0 t1 $.
 ts $f term s $.
 tt $f term t $.

 $v v x y z $.
 varv $f var v $.
 varx $f var x $.
 vary $f var y $.

 tvar $a term v $.
 tzero $a term 0 $.
 tsucc $a term S s $.

 $( The next set of axioms will give the inductive definition of wff $) $v logbinop $.
 logbinop_ $f LOGBINOP logbinop $.
 logbinopor $a LOGBINOP or $.

 logbinopimplies $a LOGBINOP implies $.
 logbinopiff $a LOGBINOP iff $.
 $v binpred $.
 binpred_ $f BINPRED binpred $.
 binpred_equals $a BINPRED = $.
 binpred_less_than $a BINPRED < $.
 $v quant $.
 quant_ $f QUANT quant $.
 quant_all $a QUANT forall $.
 quant_ex $a QUANT exists $.
 $v phi psi chi $.
 wff_phi $f wff phi $.
 wff_psi $f wff psi $.
 wff-chi $f wff chi $.
 wff_atom $a wff binpred s t $.
 wff_not $a wff not psi $.
 wff_logbinop $a wff logbinop psi phi $.
 wff_quant $a wff quant v phi $. $( We follow closely the treatment in set.mm. We do have to change the axioms "into Polish". $) ax-1 $a |- implies phi implies psi phi $.

 ax-3 $a |- implies implies not phi not psi implies psi phi $.
 $( Modus ponens: $) ${ min $e |- phi $.
 maj $e |- implies phi psi $.
 ax-mp $a |- psi $.
 $} bi1 $a |- implies iff phi psi implies phi psi $.
 bi2 $a |- implies iff phi psi implies psi phi $.

 df-or $a |- iff or phi psi implies not phi psi $.

 eq-sym $a |- implies = s t = t s $.

 $( The next two axioms were missing in the previous draft of peano.mm. They are definitely needed. $) eq-suc $a |- implies = s t = S s S t $.
 $( To handle Case A we adjoin the following axiom [which the reader should verify is correct]. $) ${ $d phi x $.
 alpha_hyp1 $e |- implies phi iff psi chi $.
 alpha_1 $a |- implies phi iff quant x psi quant x chi $.
 $} $( Next we introduce the following Metamath axiom [which the reader should verify is correct] $) ${ $d phi x $.
 alpha_hyp2 $e |- implies phi chi $.
 alpha_2 $a |- implies phi forall x chi $.
 $}
 $( The final case is when the principal connective of psi is a quantifier. This case is handled using the following axiom: $) ${ $d x y $.
 $d y t $.
 all_elim_hyp2 $e |- implies = x t iff phi chi $.
 all_elim2 $a |- implies = x t iff quant y phi quant y chi $.
 $} $( The proof of Proposition 3.1 is now complete. We apply it to phi and get that Metamath proves: |- implies = x t iff phi phi[t/x] Here phi and t stand for the particular wff and term of t under discussion and are not literal metavariables of Metamath. We also know at this point that Metamath proves: |- implies forall x phi forall x implies = x t phi We would be done if we could prove in Metamath: |- implies forall x implies = x t phi phi[t/x] But this will follow easily from the next axiom [which is inelegant but correct]. $) ${ $d x chi $.
 $d x t $.
 all_elim3_hyp1 $e |- implies = x t iff phi chi $.
 all_elim3 $a |- implies forall x implies = x t phi chi $.
 $}

 pa_ax2 $a |- implies = S x S y = x y $.
 $( ############################################################################## Additional metavariables ############################################################################## $) $v a b c d e f g h i j k l m n p q r $.
 ta $f term a $.

 wff_positive $a wff positive a $.

 df-positive $a |- iff positive a < 0 a $.


$}


${
$v rl-d101-v0-0 rl-d101-v0-1 rl-d101-v0-2 rl-d101-v0-3 rl-d101-v1-0 rl-d101-v1-1 rl-d101-v1-2 rl-d101-v1-3 rl-d101-v2-0 rl-d101-v2-1 rl-d101-v2-2 rl-d101-v2-3 rl-d101-v3-0 rl-d101-v3-1 rl-d101-v3-2 rl-d101-v3-3 rl-d101-v4-0 rl-d101-v4-1 rl-d101-v4-2 rl-d101-v4-3 rl-d101-v4-4 rl-d101-v4-5 rl-d101-v4-6 rl-d101-v4-7 rl-d101-v4-8 rl-d101-v5-0 rl-d101-v5-1 rl-d101-v5-2 rl-d101-v5-3 rl-d101-v5-4 rl-d101-v5-5 rl-d101-v5-6 rl-d101-v5-7 rl-d101-v5-8 rl-d101-v5-9 rl-d101-v5-10 rl-d101-v5-11 rl-d101-v5-12 rl-d101-v5-13 rl-d101-v5-14 rl-d101-v6-0 rl-d101-v6-1 rl-d101-v6-2 rl-d101-v6-3 $.
rl-d101-f0-0 $f BINOP rl-d101-v0-0 $.
rl-d101-f0-1 $f BINOP rl-d101-v0-1 $.
rl-d101-f0-2 $f BINOP rl-d101-v0-2 $.
rl-d101-f0-3 $f BINOP rl-d101-v0-3 $.
rl-d101-f1-0 $f BINPRED rl-d101-v1-0 $.
rl-d101-f1-1 $f BINPRED rl-d101-v1-1 $.
rl-d101-f1-2 $f BINPRED rl-d101-v1-2 $.
rl-d101-f1-3 $f BINPRED rl-d101-v1-3 $.
rl-d101-f2-0 $f LOGBINOP rl-d101-v2-0 $.
rl-d101-f2-1 $f LOGBINOP rl-d101-v2-1 $.
rl-d101-f2-2 $f LOGBINOP rl-d101-v2-2 $.
rl-d101-f2-3 $f LOGBINOP rl-d101-v2-3 $.
rl-d101-f3-0 $f QUANT rl-d101-v3-0 $.
rl-d101-f3-1 $f QUANT rl-d101-v3-1 $.
rl-d101-f3-2 $f QUANT rl-d101-v3-2 $.
rl-d101-f3-3 $f QUANT rl-d101-v3-3 $.
rl-d101-f4-0 $f term rl-d101-v4-0 $.
rl-d101-f4-1 $f term rl-d101-v4-1 $.
rl-d101-f4-2 $f term rl-d101-v4-2 $.
rl-d101-f4-3 $f term rl-d101-v4-3 $.
rl-d101-f4-4 $f term rl-d101-v4-4 $.
rl-d101-f4-5 $f term rl-d101-v4-5 $.
rl-d101-f4-6 $f term rl-d101-v4-6 $.
rl-d101-f4-7 $f term rl-d101-v4-7 $.
rl-d101-f4-8 $f term rl-d101-v4-8 $.
rl-d101-f5-0 $f var rl-d101-v5-0 $.
rl-d101-f5-1 $f var rl-d101-v5-1 $.
rl-d101-f5-2 $f var rl-d101-v5-2 $.
rl-d101-f5-3 $f var rl-d101-v5-3 $.
rl-d101-f5-4 $f var rl-d101-v5-4 $.
rl-d101-f5-5 $f var rl-d101-v5-5 $.
rl-d101-f5-6 $f var rl-d101-v5-6 $.
rl-d101-f5-7 $f var rl-d101-v5-7 $.
rl-d101-f5-8 $f var rl-d101-v5-8 $.
rl-d101-f5-9 $f var rl-d101-v5-9 $.
rl-d101-f5-10 $f var rl-d101-v5-10 $.
rl-d101-f5-11 $f var rl-d101-v5-11 $.
rl-d101-f5-12 $f var rl-d101-v5-12 $.
rl-d101-f5-13 $f var rl-d101-v5-13 $.
rl-d101-f5-14 $f var rl-d101-v5-14 $.
rl-d101-f6-0 $f wff rl-d101-v6-0 $.
rl-d101-f6-1 $f wff rl-d101-v6-1 $.
rl-d101-f6-2 $f wff rl-d101-v6-2 $.
rl-d101-f6-3 $f wff rl-d101-v6-3 $.

${
$d rl-d101-v4-8 rl-d101-v5-0 $.
$d rl-d101-v5-0 rl-d101-v5-8 $.
rl-d101-g2-h0 $e |- rl-d101-v6-0 $.
rl-d101-g2-h1 $e |- implies rl-d101-v6-0 implies = rl-d101-v5-8 rl-d101-v4-8 iff rl-d101-v6-3 rl-d101-v6-2 $.
rl-d101-g2 $p |- implies = rl-d101-v5-8 rl-d101-v4-8 iff rl-d101-v3-0 rl-d101-v5-0 rl-d101-v6-3 rl-d101-v3-0 rl-d101-v5-0 rl-d101-v6-2 $= rl-d101-f4-8 rl-d101-f5-8 rl-d101-f5-0 rl-d101-f3-0 rl-d101-f6-3 rl-d101-f6-2 rl-d101-f6-0 logbinopimplies logbinopiff rl-d101-f6-2 rl-d101-f6-3 wff_logbinop rl-d101-f5-8 tvar rl-d101-f4-8 binpred_equals wff_atom wff_logbinop rl-d101-g2-h0 rl-d101-g2-h1 ax-mp all_elim2 $.
$}
${
$d rl-d101-v5-14 rl-d101-v6-1 $.
rl-d101-g3 $p |- implies rl-d101-v6-1 forall rl-d101-v5-14 implies rl-d101-v6-2 rl-d101-v6-1 $= rl-d101-f5-14 rl-d101-f6-1 logbinopimplies rl-d101-f6-1 rl-d101-f6-2 wff_logbinop rl-d101-f6-1 rl-d101-f6-2 ax-1 alpha_2 $.
$}
${
$d rl-d101-v5-10 rl-d101-v6-3 $.
$d rl-d101-v5-13 rl-d101-v6-3 $.
rl-d101-g4-h0 $e |- implies rl-d101-v6-3 iff rl-d101-v6-1 rl-d101-v6-2 $.
rl-d101-g4 $p |- implies rl-d101-v6-3 forall rl-d101-v5-10 iff rl-d101-v3-0 rl-d101-v5-13 rl-d101-v6-1 rl-d101-v3-0 rl-d101-v5-13 rl-d101-v6-2 $= rl-d101-f5-10 rl-d101-f6-3 logbinopiff rl-d101-f5-13 rl-d101-f3-0 rl-d101-f6-2 wff_quant rl-d101-f5-13 rl-d101-f3-0 rl-d101-f6-1 wff_quant wff_logbinop rl-d101-f5-13 rl-d101-f3-0 rl-d101-f6-3 rl-d101-f6-1 rl-d101-f6-2 rl-d101-g4-h0 alpha_1 alpha_2 $.
$}
${
$d rl-d101-v4-4 rl-d101-v5-7 $.
$d rl-d101-v4-4 rl-d101-v5-8 $.
$d rl-d101-v5-3 rl-d101-v5-7 $.
$d rl-d101-v5-3 rl-d101-v5-8 $.
rl-d101-g5-h0 $e |- implies = rl-d101-v5-3 rl-d101-v4-4 iff rl-d101-v6-2 rl-d101-v6-1 $.
rl-d101-g5 $p |- implies = rl-d101-v5-3 rl-d101-v4-4 iff rl-d101-v3-1 rl-d101-v5-8 rl-d101-v3-3 rl-d101-v5-7 rl-d101-v6-2 rl-d101-v3-1 rl-d101-v5-8 rl-d101-v3-3 rl-d101-v5-7 rl-d101-v6-1 $= rl-d101-f4-4 rl-d101-f5-3 rl-d101-f5-8 rl-d101-f3-1 rl-d101-f5-7 rl-d101-f3-3 rl-d101-f6-2 wff_quant rl-d101-f5-7 rl-d101-f3-3 rl-d101-f6-1 wff_quant rl-d101-f4-4 rl-d101-f5-3 rl-d101-f5-7 rl-d101-f3-3 rl-d101-f6-2 rl-d101-f6-1 rl-d101-g5-h0 all_elim2 all_elim2 $.
$}
${
$d rl-d101-v4-8 rl-d101-v5-10 $.
$d rl-d101-v4-8 rl-d101-v5-6 $.
$d rl-d101-v5-10 rl-d101-v5-12 $.
$d rl-d101-v5-12 rl-d101-v5-6 $.
rl-d101-g6-h0 $e |- rl-d101-v6-1 $.
rl-d101-g6-h1 $e |- implies rl-d101-v6-1 implies = rl-d101-v5-12 rl-d101-v4-8 iff rl-d101-v6-3 rl-d101-v6-0 $.
rl-d101-g6 $p |- implies = rl-d101-v5-12 rl-d101-v4-8 iff rl-d101-v3-0 rl-d101-v5-6 rl-d101-v3-3 rl-d101-v5-10 rl-d101-v6-3 rl-d101-v3-0 rl-d101-v5-6 rl-d101-v3-3 rl-d101-v5-10 rl-d101-v6-0 $= rl-d101-f3-0 rl-d101-f3-3 rl-d101-f4-8 rl-d101-f5-12 rl-d101-f5-10 rl-d101-f5-6 rl-d101-f6-0 rl-d101-f6-3 rl-d101-f6-1 logbinopimplies logbinopiff rl-d101-f6-0 rl-d101-f6-3 wff_logbinop rl-d101-f5-12 tvar rl-d101-f4-8 binpred_equals wff_atom wff_logbinop rl-d101-g6-h0 rl-d101-g6-h1 ax-mp rl-d101-g5 $.
$}

${
$d rl-d101-v5-12 rl-d101-v6-1 $.
rl-d101-g8-h0 $e |- rl-d101-v6-2 $.
rl-d101-g8-h1 $e |- implies rl-d101-v6-2 implies rl-d101-v6-1 iff rl-d101-v6-3 rl-d101-v6-0 $.
rl-d101-g8 $p |- implies rl-d101-v6-1 iff rl-d101-v3-1 rl-d101-v5-12 rl-d101-v6-3 rl-d101-v3-1 rl-d101-v5-12 rl-d101-v6-0 $= rl-d101-f5-12 rl-d101-f3-1 rl-d101-f6-1 rl-d101-f6-3 rl-d101-f6-0 rl-d101-f6-2 logbinopimplies logbinopiff rl-d101-f6-0 rl-d101-f6-3 wff_logbinop rl-d101-f6-1 wff_logbinop rl-d101-g8-h0 rl-d101-g8-h1 ax-mp alpha_1 $.
$}
${
$d rl-d101-v3-2 rl-d101-v5-1 $.
$d rl-d101-v4-2 rl-d101-v5-1 $.
$d rl-d101-v4-2 rl-d101-v5-6 $.
$d rl-d101-v5-1 rl-d101-v5-6 $.
$d rl-d101-v5-1 rl-d101-v6-2 $.
rl-d101-g9-h0 $e |- rl-d101-v6-0 $.
rl-d101-g9-h1 $e |- implies rl-d101-v6-0 implies = rl-d101-v5-1 rl-d101-v4-2 iff rl-d101-v6-1 rl-d101-v6-2 $.
rl-d101-g9 $p |- implies forall rl-d101-v5-1 implies = rl-d101-v5-1 rl-d101-v4-2 rl-d101-v3-2 rl-d101-v5-6 rl-d101-v6-1 rl-d101-v3-2 rl-d101-v5-6 rl-d101-v6-2 $= rl-d101-f4-2 rl-d101-f5-1 rl-d101-f5-6 rl-d101-f3-2 rl-d101-f6-1 wff_quant rl-d101-f5-6 rl-d101-f3-2 rl-d101-f6-2 wff_quant rl-d101-f3-2 rl-d101-f4-2 rl-d101-f5-6 rl-d101-f5-1 rl-d101-f6-0 rl-d101-f6-2 rl-d101-f6-1 rl-d101-g9-h0 rl-d101-g9-h1 rl-d101-g2 all_elim3 $.
$}

${
$d rl-d101-v5-13 rl-d101-v6-1 $.
rl-d101-g18-h0 $e |- rl-d101-v6-0 $.
rl-d101-g18-h1 $e |- implies rl-d101-v6-0 implies rl-d101-v6-1 rl-d101-v6-2 $.
rl-d101-g18 $p |- implies rl-d101-v6-1 forall rl-d101-v5-13 rl-d101-v6-2 $= rl-d101-f5-13 rl-d101-f6-1 rl-d101-f6-2 rl-d101-f6-0 logbinopimplies rl-d101-f6-2 rl-d101-f6-1 wff_logbinop rl-d101-g18-h0 rl-d101-g18-h1 ax-mp alpha_2 $.
$}

${
$d rl-d101-v5-0 rl-d101-v6-1 $.
$d rl-d101-v5-9 rl-d101-v6-1 $.
rl-d101-g22-h0 $e |- rl-d101-v6-0 $.
rl-d101-g22-h1 $e |- implies rl-d101-v6-0 implies rl-d101-v6-1 iff rl-d101-v6-2 rl-d101-v6-3 $.
rl-d101-g22 $p |- implies rl-d101-v6-1 iff rl-d101-v3-2 rl-d101-v5-0 rl-d101-v3-0 rl-d101-v5-9 rl-d101-v6-2 rl-d101-v3-2 rl-d101-v5-0 rl-d101-v3-0 rl-d101-v5-9 rl-d101-v6-3 $= rl-d101-f5-0 rl-d101-f3-2 rl-d101-f6-1 rl-d101-f5-9 rl-d101-f3-0 rl-d101-f6-2 wff_quant rl-d101-f5-9 rl-d101-f3-0 rl-d101-f6-3 wff_quant rl-d101-f3-0 rl-d101-f5-9 rl-d101-f6-3 rl-d101-f6-1 rl-d101-f6-0 rl-d101-f6-2 rl-d101-g22-h0 rl-d101-g22-h1 rl-d101-g8 alpha_1 $.
$}
${
$d rl-d101-v4-0 rl-d101-v5-12 $.
$d rl-d101-v4-0 rl-d101-v5-2 $.
$d rl-d101-v5-12 rl-d101-v5-2 $.
$d rl-d101-v5-12 rl-d101-v6-1 $.
$d rl-d101-v5-12 rl-d101-v6-3 $.
$d rl-d101-v5-2 rl-d101-v6-0 $.
rl-d101-g23-h0 $e |- implies = rl-d101-v5-12 rl-d101-v4-0 iff rl-d101-v6-0 iff rl-d101-v6-3 rl-d101-v6-1 $.
rl-d101-g23 $p |- implies forall rl-d101-v5-12 implies = rl-d101-v5-12 rl-d101-v4-0 rl-d101-v6-0 iff rl-d101-v3-3 rl-d101-v5-2 rl-d101-v6-3 rl-d101-v3-3 rl-d101-v5-2 rl-d101-v6-1 $= rl-d101-f5-2 rl-d101-f3-3 rl-d101-f5-12 quant_all logbinopimplies rl-d101-f6-0 rl-d101-f5-12 tvar rl-d101-f4-0 binpred_equals wff_atom wff_logbinop wff_quant rl-d101-f6-3 rl-d101-f6-1 rl-d101-f4-0 rl-d101-f5-12 rl-d101-f6-0 logbinopiff rl-d101-f6-1 rl-d101-f6-3 wff_logbinop rl-d101-g23-h0 all_elim3 alpha_1 $.
$}

${
rl-d101-g31-h0 $e |- iff rl-d101-v6-2 rl-d101-v6-0 $.
rl-d101-g31 $p |- implies rl-d101-v6-2 rl-d101-v6-0 $= logbinopiff rl-d101-f6-0 rl-d101-f6-2 wff_logbinop logbinopimplies rl-d101-f6-0 rl-d101-f6-2 wff_logbinop rl-d101-g31-h0 rl-d101-f6-2 rl-d101-f6-0 bi1 ax-mp $.
$}

${
$d rl-d101-v5-11 rl-d101-v6-2 $.
rl-d101-g34-h0 $e |- rl-d101-v6-2 $.
rl-d101-g34-h1 $e |- implies rl-d101-v6-2 iff rl-d101-v6-0 rl-d101-v6-3 $.
rl-d101-g34 $p |- iff rl-d101-v3-3 rl-d101-v5-11 rl-d101-v6-0 rl-d101-v3-3 rl-d101-v5-11 rl-d101-v6-3 $= rl-d101-f6-2 logbinopiff rl-d101-f5-11 rl-d101-f3-3 rl-d101-f6-3 wff_quant rl-d101-f5-11 rl-d101-f3-3 rl-d101-f6-0 wff_quant wff_logbinop rl-d101-g34-h0 rl-d101-f5-11 rl-d101-f3-3 rl-d101-f6-2 rl-d101-f6-0 rl-d101-f6-3 rl-d101-g34-h1 alpha_1 ax-mp $.
$}

${
$d rl-d101-v5-5 rl-d101-v6-3 $.
rl-d101-g37-h0 $e |- iff rl-d101-v6-3 iff rl-d101-v6-1 rl-d101-v6-2 $.
rl-d101-g37 $p |- implies rl-d101-v6-3 iff rl-d101-v3-1 rl-d101-v5-5 rl-d101-v6-1 rl-d101-v3-1 rl-d101-v5-5 rl-d101-v6-2 $= rl-d101-f5-5 rl-d101-f3-1 rl-d101-f6-3 rl-d101-f6-1 rl-d101-f6-2 logbinopiff rl-d101-f6-2 rl-d101-f6-1 wff_logbinop rl-d101-f6-3 rl-d101-g37-h0 rl-d101-g31 alpha_1 $.
$}

${
rl-d101-g51-h0 $e |- implies iff positive rl-d101-v4-8 < 0 rl-d101-v4-8 rl-d101-v6-0 $.
rl-d101-g51 $p |- rl-d101-v6-0 $= logbinopiff tzero rl-d101-f4-8 binpred_less_than wff_atom rl-d101-f4-8 wff_positive wff_logbinop rl-d101-f6-0 rl-d101-f4-8 df-positive rl-d101-g51-h0 ax-mp $.
$}

${
$d rl-d101-v5-14 rl-d101-v6-1 $.
$d rl-d101-v5-8 rl-d101-v6-1 $.
rl-d101-g59-h0 $e |- implies iff positive rl-d101-v4-1 < 0 rl-d101-v4-1 rl-d101-v6-1 $.
rl-d101-g59-h1 $e |- implies rl-d101-v6-1 iff rl-d101-v6-3 rl-d101-v6-2 $.
rl-d101-g59 $p |- forall rl-d101-v5-8 iff rl-d101-v3-3 rl-d101-v5-14 rl-d101-v6-3 rl-d101-v3-3 rl-d101-v5-14 rl-d101-v6-2 $= rl-d101-f6-1 rl-d101-f5-8 quant_all logbinopiff rl-d101-f5-14 rl-d101-f3-3 rl-d101-f6-2 wff_quant rl-d101-f5-14 rl-d101-f3-3 rl-d101-f6-3 wff_quant wff_logbinop wff_quant rl-d101-f4-1 rl-d101-f6-1 rl-d101-g59-h0 rl-d101-g51 rl-d101-f3-3 rl-d101-f5-8 rl-d101-f5-14 rl-d101-f6-3 rl-d101-f6-2 rl-d101-f6-1 rl-d101-g59-h1 rl-d101-g4 ax-mp $.
$}

${
$d rl-d101-v4-8 rl-d101-v5-3 $.
$d rl-d101-v4-8 rl-d101-v5-8 $.
$d rl-d101-v4-8 rl-d101-v5-9 $.
$d rl-d101-v5-3 rl-d101-v5-8 $.
$d rl-d101-v5-3 rl-d101-v5-9 $.
$d rl-d101-v5-3 rl-d101-v6-0 $.
$d rl-d101-v5-3 rl-d101-v6-1 $.
$d rl-d101-v5-8 rl-d101-v6-3 $.
$d rl-d101-v5-9 rl-d101-v6-3 $.
rl-d101-g63-h0 $e |- implies = rl-d101-v5-3 rl-d101-v4-8 iff rl-d101-v6-3 iff rl-d101-v6-1 rl-d101-v6-0 $.
rl-d101-g63 $p |- implies forall rl-d101-v5-3 implies = rl-d101-v5-3 rl-d101-v4-8 rl-d101-v6-3 iff rl-d101-v3-0 rl-d101-v5-8 rl-d101-v3-3 rl-d101-v5-9 rl-d101-v6-1 rl-d101-v3-0 rl-d101-v5-8 rl-d101-v3-3 rl-d101-v5-9 rl-d101-v6-0 $= rl-d101-f5-8 rl-d101-f3-0 rl-d101-f5-3 quant_all logbinopimplies rl-d101-f6-3 rl-d101-f5-3 tvar rl-d101-f4-8 binpred_equals wff_atom wff_logbinop wff_quant rl-d101-f5-9 rl-d101-f3-3 rl-d101-f6-1 wff_quant rl-d101-f5-9 rl-d101-f3-3 rl-d101-f6-0 wff_quant rl-d101-f3-3 rl-d101-f4-8 rl-d101-f5-9 rl-d101-f5-3 rl-d101-f6-3 rl-d101-f6-0 rl-d101-f6-1 rl-d101-g63-h0 rl-d101-g23 alpha_1 $.
$}

${
$d rl-d101-v5-1 rl-d101-v6-1 $.
$d rl-d101-v5-10 rl-d101-v6-1 $.
rl-d101-g83-h0 $e |- iff rl-d101-v6-1 iff rl-d101-v6-3 rl-d101-v6-0 $.
rl-d101-g83 $p |- implies rl-d101-v6-1 iff rl-d101-v3-3 rl-d101-v5-1 rl-d101-v3-2 rl-d101-v5-10 rl-d101-v6-3 rl-d101-v3-3 rl-d101-v5-1 rl-d101-v3-2 rl-d101-v5-10 rl-d101-v6-0 $= rl-d101-f5-1 rl-d101-f3-3 rl-d101-f6-1 rl-d101-f5-10 rl-d101-f3-2 rl-d101-f6-3 wff_quant rl-d101-f5-10 rl-d101-f3-2 rl-d101-f6-0 wff_quant rl-d101-f3-2 rl-d101-f5-10 rl-d101-f6-3 rl-d101-f6-0 rl-d101-f6-1 rl-d101-g83-h0 rl-d101-g37 alpha_1 $.
$}

${
$d rl-d101-v4-5 rl-d101-v5-1 $.
$d rl-d101-v4-7 rl-d101-v5-1 $.
rl-d101-g94 $p |- implies = rl-d101-v4-7 rl-d101-v4-5 forall rl-d101-v5-1 = S rl-d101-v4-7 S rl-d101-v4-5 $= rl-d101-f5-1 rl-d101-f4-7 rl-d101-f4-5 binpred_equals wff_atom rl-d101-f4-7 tsucc rl-d101-f4-5 tsucc binpred_equals wff_atom rl-d101-f4-7 rl-d101-f4-5 eq-suc alpha_2 $.
$}

${
$d rl-d101-v4-4 rl-d101-v5-0 $.
$d rl-d101-v4-5 rl-d101-v5-0 $.
rl-d101-g126 $p |- implies = rl-d101-v4-5 rl-d101-v4-4 forall rl-d101-v5-0 = rl-d101-v4-4 rl-d101-v4-5 $= rl-d101-f5-0 rl-d101-f4-5 rl-d101-f4-4 binpred_equals wff_atom rl-d101-f4-4 rl-d101-f4-5 binpred_equals wff_atom rl-d101-f4-5 rl-d101-f4-4 eq-sym alpha_2 $.
$}

${
$d rl-d101-v5-11 rl-d101-v6-3 $.
$d rl-d101-v5-7 rl-d101-v6-3 $.
rl-d101-g134-h0 $e |- rl-d101-v6-1 $.
rl-d101-g134-h1 $e |- implies rl-d101-v6-1 implies rl-d101-v6-3 rl-d101-v6-0 $.
rl-d101-g134 $p |- implies rl-d101-v6-3 forall rl-d101-v5-11 forall rl-d101-v5-7 rl-d101-v6-0 $= rl-d101-f5-11 rl-d101-f6-3 rl-d101-f5-7 quant_all rl-d101-f6-0 wff_quant rl-d101-f5-7 rl-d101-f6-1 rl-d101-f6-3 rl-d101-f6-0 rl-d101-g134-h0 rl-d101-g134-h1 rl-d101-g18 alpha_2 $.
$}

${
$d rl-d101-v5-2 rl-d101-v6-0 $.
$d rl-d101-v5-3 rl-d101-v6-0 $.
$d rl-d101-v5-6 rl-d101-v6-0 $.
rl-d101-g136-h0 $e |- rl-d101-v6-1 $.
rl-d101-g136-h1 $e |- implies rl-d101-v6-1 implies rl-d101-v6-0 rl-d101-v6-3 $.
rl-d101-g136 $p |- implies rl-d101-v6-0 forall rl-d101-v5-2 forall rl-d101-v5-6 forall rl-d101-v5-3 rl-d101-v6-3 $= rl-d101-f5-2 rl-d101-f6-0 rl-d101-f5-6 quant_all rl-d101-f5-3 quant_all rl-d101-f6-3 wff_quant wff_quant rl-d101-f5-3 rl-d101-f5-6 rl-d101-f6-3 rl-d101-f6-1 rl-d101-f6-0 rl-d101-g136-h0 rl-d101-g136-h1 rl-d101-g134 alpha_2 $.
$}

${
$d rl-d101-v5-6 rl-d101-v6-1 $.
$d rl-d101-v5-8 rl-d101-v6-1 $.
rl-d101-g146-h0 $e |- implies iff positive rl-d101-v4-5 < 0 rl-d101-v4-5 rl-d101-v6-1 $.
rl-d101-g146-h1 $e |- implies rl-d101-v6-1 iff rl-d101-v6-0 rl-d101-v6-2 $.
rl-d101-g146 $p |- implies rl-d101-v6-3 forall rl-d101-v5-8 iff rl-d101-v3-1 rl-d101-v5-6 rl-d101-v6-0 rl-d101-v3-1 rl-d101-v5-6 rl-d101-v6-2 $= rl-d101-f5-8 quant_all logbinopiff rl-d101-f5-6 rl-d101-f3-1 rl-d101-f6-2 wff_quant rl-d101-f5-6 rl-d101-f3-1 rl-d101-f6-0 wff_quant wff_logbinop wff_quant logbinopimplies rl-d101-f5-8 quant_all logbinopiff rl-d101-f5-6 rl-d101-f3-1 rl-d101-f6-2 wff_quant rl-d101-f5-6 rl-d101-f3-1 rl-d101-f6-0 wff_quant wff_logbinop wff_quant rl-d101-f6-3 wff_logbinop rl-d101-f3-1 rl-d101-f4-5 rl-d101-f5-8 rl-d101-f5-6 rl-d101-f6-1 rl-d101-f6-2 rl-d101-f6-0 rl-d101-g146-h0 rl-d101-g146-h1 rl-d101-g59 rl-d101-f5-8 quant_all logbinopiff rl-d101-f5-6 rl-d101-f3-1 rl-d101-f6-2 wff_quant rl-d101-f5-6 rl-d101-f3-1 rl-d101-f6-0 wff_quant wff_logbinop wff_quant rl-d101-f6-3 ax-1 ax-mp $.
$}

${
$d rl-d101-v5-1 rl-d101-v6-2 $.
$d rl-d101-v5-7 rl-d101-v6-2 $.
rl-d101-g164-h0 $e |- rl-d101-v6-1 $.
rl-d101-g164-h1 $e |- implies iff positive rl-d101-v4-3 < 0 rl-d101-v4-3 rl-d101-v6-2 $.
rl-d101-g164-h2 $e |- implies rl-d101-v6-2 iff rl-d101-v6-0 rl-d101-v6-3 $.
rl-d101-g164 $p |- forall rl-d101-v5-1 iff rl-d101-v3-1 rl-d101-v5-7 rl-d101-v6-0 rl-d101-v3-1 rl-d101-v5-7 rl-d101-v6-3 $= rl-d101-f6-1 rl-d101-f5-1 quant_all logbinopiff rl-d101-f5-7 rl-d101-f3-1 rl-d101-f6-3 wff_quant rl-d101-f5-7 rl-d101-f3-1 rl-d101-f6-0 wff_quant wff_logbinop wff_quant rl-d101-g164-h0 rl-d101-f3-1 rl-d101-f4-3 rl-d101-f5-7 rl-d101-f5-1 rl-d101-f6-0 rl-d101-f6-2 rl-d101-f6-3 rl-d101-f6-1 rl-d101-g164-h1 rl-d101-g164-h2 rl-d101-g146 ax-mp $.
$}

${
$d rl-d101-v5-7 rl-d101-v6-1 $.
$d rl-d101-v5-9 rl-d101-v6-1 $.
rl-d101-g170-h0 $e |- iff rl-d101-v6-1 iff rl-d101-v6-0 rl-d101-v6-2 $.
rl-d101-g170 $p |- implies rl-d101-v6-1 forall rl-d101-v5-7 iff rl-d101-v3-3 rl-d101-v5-9 rl-d101-v6-0 rl-d101-v3-3 rl-d101-v5-9 rl-d101-v6-2 $= rl-d101-f5-7 rl-d101-f6-1 logbinopiff rl-d101-f5-9 rl-d101-f3-3 rl-d101-f6-2 wff_quant rl-d101-f5-9 rl-d101-f3-3 rl-d101-f6-0 wff_quant wff_logbinop rl-d101-f3-3 rl-d101-f5-9 rl-d101-f6-0 rl-d101-f6-2 rl-d101-f6-1 rl-d101-g170-h0 rl-d101-g37 alpha_2 $.
$}
${
$d rl-d101-v5-11 rl-d101-v6-3 $.
$d rl-d101-v5-3 rl-d101-v6-3 $.
rl-d101-g171-h0 $e |- rl-d101-v6-3 $.
rl-d101-g171-h1 $e |- rl-d101-v6-0 $.
rl-d101-g171-h2 $e |- implies rl-d101-v6-0 implies rl-d101-v6-3 rl-d101-v6-1 $.
rl-d101-g171 $p |- forall rl-d101-v5-11 forall rl-d101-v5-3 rl-d101-v6-1 $= rl-d101-f6-3 rl-d101-f5-11 quant_all rl-d101-f5-3 quant_all rl-d101-f6-1 wff_quant wff_quant rl-d101-g171-h0 rl-d101-f5-3 rl-d101-f5-11 rl-d101-f6-1 rl-d101-f6-0 rl-d101-f6-3 rl-d101-g171-h1 rl-d101-g171-h2 rl-d101-g134 ax-mp $.
$}
${
$d rl-d101-v5-10 rl-d101-v6-1 $.
$d rl-d101-v5-11 rl-d101-v6-1 $.
rl-d101-g172 $p |- implies rl-d101-v6-1 forall rl-d101-v5-10 forall rl-d101-v5-11 implies rl-d101-v6-0 rl-d101-v6-1 $= rl-d101-f5-10 rl-d101-f6-1 rl-d101-f5-11 quant_all logbinopimplies rl-d101-f6-1 rl-d101-f6-0 wff_logbinop wff_quant rl-d101-f5-11 rl-d101-f6-1 rl-d101-f6-0 rl-d101-g3 alpha_2 $.
$}

${
$d rl-d101-v5-0 rl-d101-v6-3 $.
$d rl-d101-v5-2 rl-d101-v6-3 $.
$d rl-d101-v5-9 rl-d101-v6-3 $.
rl-d101-g189-h0 $e |- iff rl-d101-v6-3 iff rl-d101-v6-0 rl-d101-v6-1 $.
rl-d101-g189 $p |- implies rl-d101-v6-3 forall rl-d101-v5-2 forall rl-d101-v5-0 iff rl-d101-v3-3 rl-d101-v5-9 rl-d101-v6-0 rl-d101-v3-3 rl-d101-v5-9 rl-d101-v6-1 $= rl-d101-f5-2 rl-d101-f6-3 rl-d101-f5-0 quant_all logbinopiff rl-d101-f5-9 rl-d101-f3-3 rl-d101-f6-1 wff_quant rl-d101-f5-9 rl-d101-f3-3 rl-d101-f6-0 wff_quant wff_logbinop wff_quant rl-d101-f3-3 rl-d101-f5-0 rl-d101-f5-9 rl-d101-f6-0 rl-d101-f6-3 rl-d101-f6-1 rl-d101-g189-h0 rl-d101-g170 alpha_2 $.
$}

$}


${
$v rl-d211-v0-0 rl-d211-v0-1 rl-d211-v0-2 rl-d211-v0-3 rl-d211-v1-0 rl-d211-v1-1 rl-d211-v1-2 rl-d211-v1-3 rl-d211-v2-0 rl-d211-v2-1 rl-d211-v2-2 rl-d211-v2-3 rl-d211-v3-0 rl-d211-v3-1 rl-d211-v3-2 rl-d211-v3-3 rl-d211-v4-0 rl-d211-v4-1 rl-d211-v4-2 rl-d211-v4-3 rl-d211-v4-4 rl-d211-v4-5 rl-d211-v4-6 rl-d211-v4-7 rl-d211-v4-8 rl-d211-v5-0 rl-d211-v5-1 rl-d211-v5-2 rl-d211-v5-3 rl-d211-v5-4 rl-d211-v5-5 rl-d211-v5-6 rl-d211-v5-7 rl-d211-v5-8 rl-d211-v5-9 rl-d211-v5-10 rl-d211-v5-11 rl-d211-v5-12 rl-d211-v5-13 rl-d211-v5-14 rl-d211-v6-0 rl-d211-v6-1 rl-d211-v6-2 rl-d211-v6-3 $.
rl-d211-f0-0 $f BINOP rl-d211-v0-0 $.
rl-d211-f0-1 $f BINOP rl-d211-v0-1 $.
rl-d211-f0-2 $f BINOP rl-d211-v0-2 $.
rl-d211-f0-3 $f BINOP rl-d211-v0-3 $.
rl-d211-f1-0 $f BINPRED rl-d211-v1-0 $.
rl-d211-f1-1 $f BINPRED rl-d211-v1-1 $.
rl-d211-f1-2 $f BINPRED rl-d211-v1-2 $.
rl-d211-f1-3 $f BINPRED rl-d211-v1-3 $.
rl-d211-f2-0 $f LOGBINOP rl-d211-v2-0 $.
rl-d211-f2-1 $f LOGBINOP rl-d211-v2-1 $.
rl-d211-f2-2 $f LOGBINOP rl-d211-v2-2 $.
rl-d211-f2-3 $f LOGBINOP rl-d211-v2-3 $.
rl-d211-f3-0 $f QUANT rl-d211-v3-0 $.
rl-d211-f3-1 $f QUANT rl-d211-v3-1 $.
rl-d211-f3-2 $f QUANT rl-d211-v3-2 $.
rl-d211-f3-3 $f QUANT rl-d211-v3-3 $.
rl-d211-f4-0 $f term rl-d211-v4-0 $.
rl-d211-f4-1 $f term rl-d211-v4-1 $.
rl-d211-f4-2 $f term rl-d211-v4-2 $.
rl-d211-f4-3 $f term rl-d211-v4-3 $.
rl-d211-f4-4 $f term rl-d211-v4-4 $.
rl-d211-f4-5 $f term rl-d211-v4-5 $.
rl-d211-f4-6 $f term rl-d211-v4-6 $.
rl-d211-f4-7 $f term rl-d211-v4-7 $.
rl-d211-f4-8 $f term rl-d211-v4-8 $.
rl-d211-f5-0 $f var rl-d211-v5-0 $.
rl-d211-f5-1 $f var rl-d211-v5-1 $.
rl-d211-f5-2 $f var rl-d211-v5-2 $.
rl-d211-f5-3 $f var rl-d211-v5-3 $.
rl-d211-f5-4 $f var rl-d211-v5-4 $.
rl-d211-f5-5 $f var rl-d211-v5-5 $.
rl-d211-f5-6 $f var rl-d211-v5-6 $.
rl-d211-f5-7 $f var rl-d211-v5-7 $.
rl-d211-f5-8 $f var rl-d211-v5-8 $.
rl-d211-f5-9 $f var rl-d211-v5-9 $.
rl-d211-f5-10 $f var rl-d211-v5-10 $.
rl-d211-f5-11 $f var rl-d211-v5-11 $.
rl-d211-f5-12 $f var rl-d211-v5-12 $.
rl-d211-f5-13 $f var rl-d211-v5-13 $.
rl-d211-f5-14 $f var rl-d211-v5-14 $.
rl-d211-f6-0 $f wff rl-d211-v6-0 $.
rl-d211-f6-1 $f wff rl-d211-v6-1 $.
rl-d211-f6-2 $f wff rl-d211-v6-2 $.
rl-d211-f6-3 $f wff rl-d211-v6-3 $.

${
$d rl-d211-v5-6 rl-d211-v6-3 $.
rl-d211-g18-h0 $e |- rl-d211-v6-3 $.
rl-d211-g18-h1 $e |- implies rl-d211-v6-3 rl-d211-v6-0 $.
rl-d211-g18 $p |- forall rl-d211-v5-6 rl-d211-v6-0 $= rl-d211-f6-3 rl-d211-f5-6 quant_all rl-d211-f6-0 wff_quant rl-d211-g18-h0 rl-d211-f5-6 rl-d211-f6-3 rl-d211-f6-0 rl-d211-g18-h1 alpha_2 ax-mp $.
$}

${
$d rl-d211-v5-7 rl-d211-v6-3 $.
rl-d211-g20-h0 $e |- rl-d211-v6-0 $.
rl-d211-g20-h1 $e |- implies rl-d211-v6-0 implies rl-d211-v6-3 iff rl-d211-v6-1 rl-d211-v6-2 $.
rl-d211-g20 $p |- implies rl-d211-v6-3 iff exists rl-d211-v5-7 rl-d211-v6-1 exists rl-d211-v5-7 rl-d211-v6-2 $= rl-d211-f5-7 quant_ex rl-d211-f6-3 rl-d211-f6-1 rl-d211-f6-2 rl-d211-f6-0 logbinopimplies logbinopiff rl-d211-f6-2 rl-d211-f6-1 wff_logbinop rl-d211-f6-3 wff_logbinop rl-d211-g20-h0 rl-d211-g20-h1 ax-mp alpha_1 $.
$}

${
$d rl-d211-v5-0 rl-d211-v6-2 $.
$d rl-d211-v5-3 rl-d211-v6-2 $.
rl-d211-g26-h0 $e |- rl-d211-v6-0 $.
rl-d211-g26-h1 $e |- implies rl-d211-v6-0 implies rl-d211-v6-2 iff rl-d211-v6-3 rl-d211-v6-1 $.
rl-d211-g26 $p |- implies rl-d211-v6-2 iff rl-d211-v3-0 rl-d211-v5-0 exists rl-d211-v5-3 rl-d211-v6-3 rl-d211-v3-0 rl-d211-v5-0 exists rl-d211-v5-3 rl-d211-v6-1 $= rl-d211-f5-0 rl-d211-f3-0 rl-d211-f6-2 rl-d211-f5-3 quant_ex rl-d211-f6-3 wff_quant rl-d211-f5-3 quant_ex rl-d211-f6-1 wff_quant rl-d211-f5-3 rl-d211-f6-0 rl-d211-f6-3 rl-d211-f6-1 rl-d211-f6-2 rl-d211-g26-h0 rl-d211-g26-h1 rl-d211-g20 alpha_1 $.
$}

${
$d rl-d211-v4-3 rl-d211-v5-0 $.
$d rl-d211-v5-0 rl-d211-v5-6 $.
rl-d211-g73-h0 $e |- = rl-d211-v5-6 rl-d211-v4-3 $.
rl-d211-g73-h1 $e |- implies = rl-d211-v5-6 rl-d211-v4-3 iff rl-d211-v6-0 rl-d211-v6-1 $.
rl-d211-g73 $p |- iff rl-d211-v3-1 rl-d211-v5-0 rl-d211-v6-0 rl-d211-v3-1 rl-d211-v5-0 rl-d211-v6-1 $= rl-d211-f5-6 tvar rl-d211-f4-3 binpred_equals wff_atom logbinopiff rl-d211-f5-0 rl-d211-f3-1 rl-d211-f6-1 wff_quant rl-d211-f5-0 rl-d211-f3-1 rl-d211-f6-0 wff_quant wff_logbinop rl-d211-g73-h0 rl-d211-f4-3 rl-d211-f5-6 rl-d211-f5-0 rl-d211-f3-1 rl-d211-f6-0 rl-d211-f6-1 rl-d211-g73-h1 all_elim2 ax-mp $.
$}

${
$d rl-d211-v5-1 rl-d211-v5-4 $.
$d rl-d211-v5-1 rl-d211-v5-6 $.
rl-d211-g122 $p |- implies = S rl-d211-v5-6 S rl-d211-v5-4 forall rl-d211-v5-1 = rl-d211-v5-6 rl-d211-v5-4 $= rl-d211-f5-1 rl-d211-f5-6 tvar tsucc rl-d211-f5-4 tvar tsucc binpred_equals wff_atom rl-d211-f5-6 tvar rl-d211-f5-4 tvar binpred_equals wff_atom rl-d211-f5-6 rl-d211-f5-4 pa_ax2 alpha_2 $.
$}

${
$d rl-d211-v5-0 rl-d211-v5-2 $.
$d rl-d211-v5-0 rl-d211-v5-7 $.
$d rl-d211-v5-11 rl-d211-v5-2 $.
$d rl-d211-v5-11 rl-d211-v5-7 $.
rl-d211-g165 $p |- implies = S rl-d211-v5-7 S rl-d211-v5-2 forall rl-d211-v5-0 forall rl-d211-v5-11 = rl-d211-v5-7 rl-d211-v5-2 $= rl-d211-f5-0 rl-d211-f5-7 tvar tsucc rl-d211-f5-2 tvar tsucc binpred_equals wff_atom rl-d211-f5-11 quant_all rl-d211-f5-7 tvar rl-d211-f5-2 tvar binpred_equals wff_atom wff_quant rl-d211-f5-11 rl-d211-f5-2 rl-d211-f5-7 rl-d211-g122 alpha_2 $.
$}

$}


${
$v rl-d307-v0-0 rl-d307-v0-1 rl-d307-v0-2 rl-d307-v0-3 rl-d307-v1-0 rl-d307-v1-1 rl-d307-v1-2 rl-d307-v1-3 rl-d307-v2-0 rl-d307-v2-1 rl-d307-v2-2 rl-d307-v2-3 rl-d307-v3-0 rl-d307-v3-1 rl-d307-v3-2 rl-d307-v3-3 rl-d307-v4-0 rl-d307-v4-1 rl-d307-v4-2 rl-d307-v4-3 rl-d307-v4-4 rl-d307-v4-5 rl-d307-v4-6 rl-d307-v4-7 rl-d307-v4-8 rl-d307-v5-0 rl-d307-v5-1 rl-d307-v5-2 rl-d307-v5-3 rl-d307-v5-4 rl-d307-v5-5 rl-d307-v5-6 rl-d307-v5-7 rl-d307-v5-8 rl-d307-v5-9 rl-d307-v5-10 rl-d307-v5-11 rl-d307-v5-12 rl-d307-v5-13 rl-d307-v5-14 rl-d307-v6-0 rl-d307-v6-1 rl-d307-v6-2 rl-d307-v6-3 $.
rl-d307-f0-0 $f BINOP rl-d307-v0-0 $.
rl-d307-f0-1 $f BINOP rl-d307-v0-1 $.
rl-d307-f0-2 $f BINOP rl-d307-v0-2 $.
rl-d307-f0-3 $f BINOP rl-d307-v0-3 $.
rl-d307-f1-0 $f BINPRED rl-d307-v1-0 $.
rl-d307-f1-1 $f BINPRED rl-d307-v1-1 $.
rl-d307-f1-2 $f BINPRED rl-d307-v1-2 $.
rl-d307-f1-3 $f BINPRED rl-d307-v1-3 $.
rl-d307-f2-0 $f LOGBINOP rl-d307-v2-0 $.
rl-d307-f2-1 $f LOGBINOP rl-d307-v2-1 $.
rl-d307-f2-2 $f LOGBINOP rl-d307-v2-2 $.
rl-d307-f2-3 $f LOGBINOP rl-d307-v2-3 $.
rl-d307-f3-0 $f QUANT rl-d307-v3-0 $.
rl-d307-f3-1 $f QUANT rl-d307-v3-1 $.
rl-d307-f3-2 $f QUANT rl-d307-v3-2 $.
rl-d307-f3-3 $f QUANT rl-d307-v3-3 $.
rl-d307-f4-0 $f term rl-d307-v4-0 $.
rl-d307-f4-1 $f term rl-d307-v4-1 $.
rl-d307-f4-2 $f term rl-d307-v4-2 $.
rl-d307-f4-3 $f term rl-d307-v4-3 $.
rl-d307-f4-4 $f term rl-d307-v4-4 $.
rl-d307-f4-5 $f term rl-d307-v4-5 $.
rl-d307-f4-6 $f term rl-d307-v4-6 $.
rl-d307-f4-7 $f term rl-d307-v4-7 $.
rl-d307-f4-8 $f term rl-d307-v4-8 $.
rl-d307-f5-0 $f var rl-d307-v5-0 $.
rl-d307-f5-1 $f var rl-d307-v5-1 $.
rl-d307-f5-2 $f var rl-d307-v5-2 $.
rl-d307-f5-3 $f var rl-d307-v5-3 $.
rl-d307-f5-4 $f var rl-d307-v5-4 $.
rl-d307-f5-5 $f var rl-d307-v5-5 $.
rl-d307-f5-6 $f var rl-d307-v5-6 $.
rl-d307-f5-7 $f var rl-d307-v5-7 $.
rl-d307-f5-8 $f var rl-d307-v5-8 $.
rl-d307-f5-9 $f var rl-d307-v5-9 $.
rl-d307-f5-10 $f var rl-d307-v5-10 $.
rl-d307-f5-11 $f var rl-d307-v5-11 $.
rl-d307-f5-12 $f var rl-d307-v5-12 $.
rl-d307-f5-13 $f var rl-d307-v5-13 $.
rl-d307-f5-14 $f var rl-d307-v5-14 $.
rl-d307-f6-0 $f wff rl-d307-v6-0 $.
rl-d307-f6-1 $f wff rl-d307-v6-1 $.
rl-d307-f6-2 $f wff rl-d307-v6-2 $.
rl-d307-f6-3 $f wff rl-d307-v6-3 $.

${
$d rl-d307-v5-13 rl-d307-v6-3 $.
rl-d307-g14-h0 $e |- rl-d307-v6-1 $.
rl-d307-g14-h1 $e |- implies rl-d307-v6-1 implies rl-d307-v6-3 iff rl-d307-v6-0 rl-d307-v6-2 $.
rl-d307-g14 $p |- implies rl-d307-v6-3 iff rl-d307-v3-0 rl-d307-v5-13 rl-d307-v6-0 rl-d307-v3-0 rl-d307-v5-13 rl-d307-v6-2 $= rl-d307-f5-13 rl-d307-f3-0 rl-d307-f6-3 rl-d307-f6-0 rl-d307-f6-2 rl-d307-f6-1 logbinopimplies logbinopiff rl-d307-f6-2 rl-d307-f6-0 wff_logbinop rl-d307-f6-3 wff_logbinop rl-d307-g14-h0 rl-d307-g14-h1 ax-mp alpha_1 $.
$}

${
rl-d307-g23-h0 $e |- rl-d307-v6-1 $.
rl-d307-g23 $p |- implies rl-d307-v6-0 rl-d307-v6-1 $= rl-d307-f6-1 logbinopimplies rl-d307-f6-1 rl-d307-f6-0 wff_logbinop rl-d307-g23-h0 rl-d307-f6-1 rl-d307-f6-0 ax-1 ax-mp $.
$}

${
rl-d307-g33 $p |- implies rl-d307-v6-3 implies implies not rl-d307-v6-0 not rl-d307-v6-2 implies rl-d307-v6-2 rl-d307-v6-0 $= logbinopimplies logbinopimplies rl-d307-f6-0 rl-d307-f6-2 wff_logbinop logbinopimplies rl-d307-f6-2 wff_not rl-d307-f6-0 wff_not wff_logbinop wff_logbinop logbinopimplies logbinopimplies logbinopimplies rl-d307-f6-0 rl-d307-f6-2 wff_logbinop logbinopimplies rl-d307-f6-2 wff_not rl-d307-f6-0 wff_not wff_logbinop wff_logbinop rl-d307-f6-3 wff_logbinop rl-d307-f6-0 rl-d307-f6-2 ax-3 logbinopimplies logbinopimplies rl-d307-f6-0 rl-d307-f6-2 wff_logbinop logbinopimplies rl-d307-f6-2 wff_not rl-d307-f6-0 wff_not wff_logbinop wff_logbinop rl-d307-f6-3 ax-1 ax-mp $.
$}

${
$d rl-d307-v5-0 rl-d307-v6-0 $.
rl-d307-g53-h0 $e |- iff iff rl-d307-v6-1 rl-d307-v6-3 rl-d307-v6-0 $.
rl-d307-g53 $p |- implies rl-d307-v6-0 iff rl-d307-v3-3 rl-d307-v5-0 rl-d307-v6-1 rl-d307-v3-3 rl-d307-v5-0 rl-d307-v6-3 $= rl-d307-f3-3 rl-d307-f5-0 rl-d307-f6-1 logbinopiff rl-d307-f6-0 logbinopiff rl-d307-f6-3 rl-d307-f6-1 wff_logbinop wff_logbinop rl-d307-f6-3 rl-d307-f6-0 rl-d307-g53-h0 logbinopiff rl-d307-f6-3 rl-d307-f6-1 wff_logbinop rl-d307-f6-0 bi2 rl-d307-g14 $.
$}

${
$d rl-d307-v5-0 rl-d307-v6-1 $.
rl-d307-g57-h0 $e |- iff rl-d307-v6-0 rl-d307-v6-3 $.
rl-d307-g57 $p |- implies rl-d307-v6-1 iff rl-d307-v3-0 rl-d307-v5-0 rl-d307-v6-0 rl-d307-v3-0 rl-d307-v5-0 rl-d307-v6-3 $= rl-d307-f5-0 rl-d307-f3-0 rl-d307-f6-1 rl-d307-f6-0 rl-d307-f6-3 rl-d307-f6-1 logbinopiff rl-d307-f6-3 rl-d307-f6-0 wff_logbinop rl-d307-g57-h0 rl-d307-g23 alpha_1 $.
$}

${
$d rl-d307-v4-4 rl-d307-v5-6 $.
$d rl-d307-v4-7 rl-d307-v5-6 $.
rl-d307-g60 $p |- implies = rl-d307-v4-7 rl-d307-v4-4 forall rl-d307-v5-6 = rl-d307-v4-4 rl-d307-v4-7 $= rl-d307-f5-6 rl-d307-f4-7 rl-d307-f4-4 binpred_equals wff_atom rl-d307-f4-4 rl-d307-f4-7 binpred_equals wff_atom rl-d307-f4-7 rl-d307-f4-4 eq-sym alpha_2 $.
$}

${
rl-d307-g67-h0 $e |- iff rl-d307-v6-0 rl-d307-v6-3 $.
rl-d307-g67 $p |- implies rl-d307-v6-3 rl-d307-v6-0 $= logbinopiff rl-d307-f6-3 rl-d307-f6-0 wff_logbinop logbinopimplies rl-d307-f6-0 rl-d307-f6-3 wff_logbinop rl-d307-g67-h0 rl-d307-f6-0 rl-d307-f6-3 bi2 ax-mp $.
$}

${
$d rl-d307-v4-2 rl-d307-v5-13 $.
$d rl-d307-v4-2 rl-d307-v5-4 $.
$d rl-d307-v4-3 rl-d307-v5-13 $.
$d rl-d307-v4-3 rl-d307-v5-4 $.
rl-d307-g72 $p |- implies = rl-d307-v4-2 rl-d307-v4-3 forall rl-d307-v5-13 forall rl-d307-v5-4 = rl-d307-v4-3 rl-d307-v4-2 $= rl-d307-f5-13 rl-d307-f4-2 rl-d307-f4-3 binpred_equals wff_atom rl-d307-f5-4 quant_all rl-d307-f4-3 rl-d307-f4-2 binpred_equals wff_atom wff_quant rl-d307-f4-3 rl-d307-f4-2 rl-d307-f5-4 rl-d307-g60 alpha_2 $.
$}

${
$d rl-d307-v4-2 rl-d307-v5-2 $.
$d rl-d307-v4-2 rl-d307-v5-3 $.
$d rl-d307-v4-6 rl-d307-v5-2 $.
$d rl-d307-v4-6 rl-d307-v5-3 $.
rl-d307-g76 $p |- implies = rl-d307-v4-2 rl-d307-v4-6 forall rl-d307-v5-3 forall rl-d307-v5-3 forall rl-d307-v5-2 = rl-d307-v4-6 rl-d307-v4-2 $= rl-d307-f5-3 rl-d307-f4-2 rl-d307-f4-6 binpred_equals wff_atom rl-d307-f5-3 quant_all rl-d307-f5-2 quant_all rl-d307-f4-6 rl-d307-f4-2 binpred_equals wff_atom wff_quant wff_quant rl-d307-f4-2 rl-d307-f4-6 rl-d307-f5-2 rl-d307-f5-3 rl-d307-g72 alpha_2 $.
$}

${
$d rl-d307-v4-1 rl-d307-v5-0 $.
$d rl-d307-v4-1 rl-d307-v5-11 $.
$d rl-d307-v4-7 rl-d307-v5-0 $.
$d rl-d307-v4-7 rl-d307-v5-11 $.
rl-d307-g90-h0 $e |- = rl-d307-v4-7 rl-d307-v4-1 $.
rl-d307-g90 $p |- forall rl-d307-v5-0 forall rl-d307-v5-0 forall rl-d307-v5-11 = rl-d307-v4-1 rl-d307-v4-7 $= rl-d307-f4-7 rl-d307-f4-1 binpred_equals wff_atom rl-d307-f5-0 quant_all rl-d307-f5-0 quant_all rl-d307-f5-11 quant_all rl-d307-f4-1 rl-d307-f4-7 binpred_equals wff_atom wff_quant wff_quant wff_quant rl-d307-g90-h0 rl-d307-f4-7 rl-d307-f4-1 rl-d307-f5-11 rl-d307-f5-0 rl-d307-g76 ax-mp $.
$}

${
$d rl-d307-v5-5 rl-d307-v6-1 $.
rl-d307-g104-h0 $e |- iff rl-d307-v6-2 rl-d307-v6-1 $.
rl-d307-g104 $p |- implies rl-d307-v6-1 forall rl-d307-v5-5 rl-d307-v6-2 $= rl-d307-f5-5 rl-d307-f6-1 rl-d307-f6-2 rl-d307-f6-2 rl-d307-f6-1 rl-d307-g104-h0 rl-d307-g67 alpha_2 $.
$}

${
$d rl-d307-v5-13 rl-d307-v6-3 $.
$d rl-d307-v5-14 rl-d307-v6-3 $.
rl-d307-g112-h0 $e |- iff rl-d307-v6-0 rl-d307-v6-3 $.
rl-d307-g112 $p |- implies rl-d307-v6-3 forall rl-d307-v5-13 forall rl-d307-v5-14 rl-d307-v6-0 $= rl-d307-f5-13 rl-d307-f6-3 rl-d307-f5-14 quant_all rl-d307-f6-0 wff_quant rl-d307-f5-14 rl-d307-f6-3 rl-d307-f6-0 rl-d307-g112-h0 rl-d307-g104 alpha_2 $.
$}

${
$d rl-d307-v5-0 rl-d307-v6-0 $.
$d rl-d307-v5-4 rl-d307-v6-0 $.
$d rl-d307-v5-8 rl-d307-v6-0 $.
rl-d307-g179-h0 $e |- iff rl-d307-v6-3 rl-d307-v6-0 $.
rl-d307-g179 $p |- implies rl-d307-v6-0 forall rl-d307-v5-0 forall rl-d307-v5-8 forall rl-d307-v5-4 rl-d307-v6-3 $= rl-d307-f5-0 rl-d307-f6-0 rl-d307-f5-8 quant_all rl-d307-f5-4 quant_all rl-d307-f6-3 wff_quant wff_quant rl-d307-f5-8 rl-d307-f5-4 rl-d307-f6-3 rl-d307-f6-0 rl-d307-g179-h0 rl-d307-g112 alpha_2 $.
$}

$}


${
$v rl-d401-v0-0 rl-d401-v0-1 rl-d401-v0-2 rl-d401-v0-3 rl-d401-v1-0 rl-d401-v1-1 rl-d401-v1-2 rl-d401-v1-3 rl-d401-v2-0 rl-d401-v2-1 rl-d401-v2-2 rl-d401-v2-3 rl-d401-v3-0 rl-d401-v3-1 rl-d401-v3-2 rl-d401-v3-3 rl-d401-v4-0 rl-d401-v4-1 rl-d401-v4-2 rl-d401-v4-3 rl-d401-v4-4 rl-d401-v4-5 rl-d401-v4-6 rl-d401-v4-7 rl-d401-v4-8 rl-d401-v5-0 rl-d401-v5-1 rl-d401-v5-2 rl-d401-v5-3 rl-d401-v5-4 rl-d401-v5-5 rl-d401-v5-6 rl-d401-v5-7 rl-d401-v5-8 rl-d401-v5-9 rl-d401-v5-10 rl-d401-v5-11 rl-d401-v5-12 rl-d401-v5-13 rl-d401-v5-14 rl-d401-v6-0 rl-d401-v6-1 rl-d401-v6-2 rl-d401-v6-3 $.
rl-d401-f0-0 $f BINOP rl-d401-v0-0 $.
rl-d401-f0-1 $f BINOP rl-d401-v0-1 $.
rl-d401-f0-2 $f BINOP rl-d401-v0-2 $.
rl-d401-f0-3 $f BINOP rl-d401-v0-3 $.
rl-d401-f1-0 $f BINPRED rl-d401-v1-0 $.
rl-d401-f1-1 $f BINPRED rl-d401-v1-1 $.
rl-d401-f1-2 $f BINPRED rl-d401-v1-2 $.
rl-d401-f1-3 $f BINPRED rl-d401-v1-3 $.
rl-d401-f2-0 $f LOGBINOP rl-d401-v2-0 $.
rl-d401-f2-1 $f LOGBINOP rl-d401-v2-1 $.
rl-d401-f2-2 $f LOGBINOP rl-d401-v2-2 $.
rl-d401-f2-3 $f LOGBINOP rl-d401-v2-3 $.
rl-d401-f3-0 $f QUANT rl-d401-v3-0 $.
rl-d401-f3-1 $f QUANT rl-d401-v3-1 $.
rl-d401-f3-2 $f QUANT rl-d401-v3-2 $.
rl-d401-f3-3 $f QUANT rl-d401-v3-3 $.
rl-d401-f4-0 $f term rl-d401-v4-0 $.
rl-d401-f4-1 $f term rl-d401-v4-1 $.
rl-d401-f4-2 $f term rl-d401-v4-2 $.
rl-d401-f4-3 $f term rl-d401-v4-3 $.
rl-d401-f4-4 $f term rl-d401-v4-4 $.
rl-d401-f4-5 $f term rl-d401-v4-5 $.
rl-d401-f4-6 $f term rl-d401-v4-6 $.
rl-d401-f4-7 $f term rl-d401-v4-7 $.
rl-d401-f4-8 $f term rl-d401-v4-8 $.
rl-d401-f5-0 $f var rl-d401-v5-0 $.
rl-d401-f5-1 $f var rl-d401-v5-1 $.
rl-d401-f5-2 $f var rl-d401-v5-2 $.
rl-d401-f5-3 $f var rl-d401-v5-3 $.
rl-d401-f5-4 $f var rl-d401-v5-4 $.
rl-d401-f5-5 $f var rl-d401-v5-5 $.
rl-d401-f5-6 $f var rl-d401-v5-6 $.
rl-d401-f5-7 $f var rl-d401-v5-7 $.
rl-d401-f5-8 $f var rl-d401-v5-8 $.
rl-d401-f5-9 $f var rl-d401-v5-9 $.
rl-d401-f5-10 $f var rl-d401-v5-10 $.
rl-d401-f5-11 $f var rl-d401-v5-11 $.
rl-d401-f5-12 $f var rl-d401-v5-12 $.
rl-d401-f5-13 $f var rl-d401-v5-13 $.
rl-d401-f5-14 $f var rl-d401-v5-14 $.
rl-d401-f6-0 $f wff rl-d401-v6-0 $.
rl-d401-f6-1 $f wff rl-d401-v6-1 $.
rl-d401-f6-2 $f wff rl-d401-v6-2 $.
rl-d401-f6-3 $f wff rl-d401-v6-3 $.

${
rl-d401-g43-h0 $e |- = rl-d401-v4-4 rl-d401-v4-6 $.
rl-d401-g43 $p |- = rl-d401-v4-6 rl-d401-v4-4 $= rl-d401-f4-4 rl-d401-f4-6 binpred_equals wff_atom rl-d401-f4-6 rl-d401-f4-4 binpred_equals wff_atom rl-d401-g43-h0 rl-d401-f4-4 rl-d401-f4-6 eq-sym ax-mp $.
$}

${
$d rl-d401-v4-1 rl-d401-v5-4 $.
$d rl-d401-v4-5 rl-d401-v5-4 $.
rl-d401-g65 $p |- implies = rl-d401-v4-1 rl-d401-v4-5 forall rl-d401-v5-4 = S rl-d401-v4-1 S rl-d401-v4-5 $= rl-d401-f5-4 rl-d401-f4-1 rl-d401-f4-5 binpred_equals wff_atom rl-d401-f4-1 tsucc rl-d401-f4-5 tsucc binpred_equals wff_atom rl-d401-f4-1 rl-d401-f4-5 eq-suc alpha_2 $.
$}

${
rl-d401-g99-h0 $e |- implies not rl-d401-v6-0 not rl-d401-v6-1 $.
rl-d401-g99 $p |- implies rl-d401-v6-1 rl-d401-v6-0 $= logbinopimplies rl-d401-f6-1 wff_not rl-d401-f6-0 wff_not wff_logbinop logbinopimplies rl-d401-f6-0 rl-d401-f6-1 wff_logbinop rl-d401-g99-h0 rl-d401-f6-0 rl-d401-f6-1 ax-3 ax-mp $.
$}
${
$d rl-d401-v5-11 rl-d401-v6-2 $.
rl-d401-g100-h0 $e |- implies not iff rl-d401-v6-1 rl-d401-v6-0 not rl-d401-v6-2 $.
rl-d401-g100 $p |- implies rl-d401-v6-2 iff rl-d401-v3-1 rl-d401-v5-11 rl-d401-v6-1 rl-d401-v3-1 rl-d401-v5-11 rl-d401-v6-0 $= rl-d401-f5-11 rl-d401-f3-1 rl-d401-f6-2 rl-d401-f6-1 rl-d401-f6-0 logbinopiff rl-d401-f6-0 rl-d401-f6-1 wff_logbinop rl-d401-f6-2 rl-d401-g100-h0 rl-d401-g99 alpha_1 $.
$}

${
rl-d401-g103-h0 $e |- rl-d401-v6-3 $.
rl-d401-g103-h1 $e |- implies rl-d401-v6-3 = rl-d401-v4-2 rl-d401-v4-6 $.
rl-d401-g103 $p |- = S rl-d401-v4-2 S rl-d401-v4-6 $= rl-d401-f4-2 rl-d401-f4-6 binpred_equals wff_atom rl-d401-f4-2 tsucc rl-d401-f4-6 tsucc binpred_equals wff_atom rl-d401-f6-3 rl-d401-f4-2 rl-d401-f4-6 binpred_equals wff_atom rl-d401-g103-h0 rl-d401-g103-h1 ax-mp rl-d401-f4-2 rl-d401-f4-6 eq-suc ax-mp $.
$}

${
$d rl-d401-v4-4 rl-d401-v5-8 $.
$d rl-d401-v5-8 rl-d401-v6-0 $.
rl-d401-g113-h0 $e |- implies not iff rl-d401-v6-2 rl-d401-v6-0 not = rl-d401-v5-8 rl-d401-v4-4 $.
rl-d401-g113 $p |- implies forall rl-d401-v5-8 implies = rl-d401-v5-8 rl-d401-v4-4 rl-d401-v6-2 rl-d401-v6-0 $= rl-d401-f4-4 rl-d401-f5-8 rl-d401-f6-2 rl-d401-f6-0 logbinopiff rl-d401-f6-0 rl-d401-f6-2 wff_logbinop rl-d401-f5-8 tvar rl-d401-f4-4 binpred_equals wff_atom rl-d401-g113-h0 rl-d401-g99 all_elim3 $.
$}

${
$d rl-d401-v4-1 rl-d401-v5-10 $.
$d rl-d401-v4-1 rl-d401-v5-4 $.
$d rl-d401-v4-3 rl-d401-v5-10 $.
$d rl-d401-v4-3 rl-d401-v5-4 $.
rl-d401-g156 $p |- implies = rl-d401-v4-3 rl-d401-v4-1 forall rl-d401-v5-10 forall rl-d401-v5-4 = S rl-d401-v4-3 S rl-d401-v4-1 $= rl-d401-f5-10 rl-d401-f4-3 rl-d401-f4-1 binpred_equals wff_atom rl-d401-f5-4 quant_all rl-d401-f4-3 tsucc rl-d401-f4-1 tsucc binpred_equals wff_atom wff_quant rl-d401-f4-3 rl-d401-f4-1 rl-d401-f5-4 rl-d401-g65 alpha_2 $.
$}

$}


${
$v rl-d503-v0-0 rl-d503-v0-1 rl-d503-v0-2 rl-d503-v0-3 rl-d503-v1-0 rl-d503-v1-1 rl-d503-v1-2 rl-d503-v1-3 rl-d503-v2-0 rl-d503-v2-1 rl-d503-v2-2 rl-d503-v2-3 rl-d503-v3-0 rl-d503-v3-1 rl-d503-v3-2 rl-d503-v3-3 rl-d503-v4-0 rl-d503-v4-1 rl-d503-v4-2 rl-d503-v4-3 rl-d503-v4-4 rl-d503-v4-5 rl-d503-v4-6 rl-d503-v4-7 rl-d503-v4-8 rl-d503-v5-0 rl-d503-v5-1 rl-d503-v5-2 rl-d503-v5-3 rl-d503-v5-4 rl-d503-v5-5 rl-d503-v5-6 rl-d503-v5-7 rl-d503-v5-8 rl-d503-v5-9 rl-d503-v5-10 rl-d503-v5-11 rl-d503-v5-12 rl-d503-v5-13 rl-d503-v5-14 rl-d503-v6-0 rl-d503-v6-1 rl-d503-v6-2 rl-d503-v6-3 $.
rl-d503-f0-0 $f BINOP rl-d503-v0-0 $.
rl-d503-f0-1 $f BINOP rl-d503-v0-1 $.
rl-d503-f0-2 $f BINOP rl-d503-v0-2 $.
rl-d503-f0-3 $f BINOP rl-d503-v0-3 $.
rl-d503-f1-0 $f BINPRED rl-d503-v1-0 $.
rl-d503-f1-1 $f BINPRED rl-d503-v1-1 $.
rl-d503-f1-2 $f BINPRED rl-d503-v1-2 $.
rl-d503-f1-3 $f BINPRED rl-d503-v1-3 $.
rl-d503-f2-0 $f LOGBINOP rl-d503-v2-0 $.
rl-d503-f2-1 $f LOGBINOP rl-d503-v2-1 $.
rl-d503-f2-2 $f LOGBINOP rl-d503-v2-2 $.
rl-d503-f2-3 $f LOGBINOP rl-d503-v2-3 $.
rl-d503-f3-0 $f QUANT rl-d503-v3-0 $.
rl-d503-f3-1 $f QUANT rl-d503-v3-1 $.
rl-d503-f3-2 $f QUANT rl-d503-v3-2 $.
rl-d503-f3-3 $f QUANT rl-d503-v3-3 $.
rl-d503-f4-0 $f term rl-d503-v4-0 $.
rl-d503-f4-1 $f term rl-d503-v4-1 $.
rl-d503-f4-2 $f term rl-d503-v4-2 $.
rl-d503-f4-3 $f term rl-d503-v4-3 $.
rl-d503-f4-4 $f term rl-d503-v4-4 $.
rl-d503-f4-5 $f term rl-d503-v4-5 $.
rl-d503-f4-6 $f term rl-d503-v4-6 $.
rl-d503-f4-7 $f term rl-d503-v4-7 $.
rl-d503-f4-8 $f term rl-d503-v4-8 $.
rl-d503-f5-0 $f var rl-d503-v5-0 $.
rl-d503-f5-1 $f var rl-d503-v5-1 $.
rl-d503-f5-2 $f var rl-d503-v5-2 $.
rl-d503-f5-3 $f var rl-d503-v5-3 $.
rl-d503-f5-4 $f var rl-d503-v5-4 $.
rl-d503-f5-5 $f var rl-d503-v5-5 $.
rl-d503-f5-6 $f var rl-d503-v5-6 $.
rl-d503-f5-7 $f var rl-d503-v5-7 $.
rl-d503-f5-8 $f var rl-d503-v5-8 $.
rl-d503-f5-9 $f var rl-d503-v5-9 $.
rl-d503-f5-10 $f var rl-d503-v5-10 $.
rl-d503-f5-11 $f var rl-d503-v5-11 $.
rl-d503-f5-12 $f var rl-d503-v5-12 $.
rl-d503-f5-13 $f var rl-d503-v5-13 $.
rl-d503-f5-14 $f var rl-d503-v5-14 $.
rl-d503-f6-0 $f wff rl-d503-v6-0 $.
rl-d503-f6-1 $f wff rl-d503-v6-1 $.
rl-d503-f6-2 $f wff rl-d503-v6-2 $.
rl-d503-f6-3 $f wff rl-d503-v6-3 $.

${
$d rl-d503-v4-5 rl-d503-v5-5 $.
$d rl-d503-v4-6 rl-d503-v5-5 $.
rl-d503-g15 $p |- implies = rl-d503-v4-5 rl-d503-v4-6 forall rl-d503-v5-5 = S rl-d503-v4-5 S rl-d503-v4-6 $= rl-d503-f5-5 rl-d503-f4-5 rl-d503-f4-6 binpred_equals wff_atom rl-d503-f4-5 tsucc rl-d503-f4-6 tsucc binpred_equals wff_atom rl-d503-f4-5 rl-d503-f4-6 eq-suc alpha_2 $.
$}

${
$d rl-d503-v4-4 rl-d503-v5-10 $.
$d rl-d503-v4-4 rl-d503-v5-8 $.
$d rl-d503-v4-6 rl-d503-v5-10 $.
$d rl-d503-v4-6 rl-d503-v5-8 $.
rl-d503-g62 $p |- implies = rl-d503-v4-6 rl-d503-v4-4 forall rl-d503-v5-10 forall rl-d503-v5-8 = S rl-d503-v4-6 S rl-d503-v4-4 $= rl-d503-f5-10 rl-d503-f4-6 rl-d503-f4-4 binpred_equals wff_atom rl-d503-f5-8 quant_all rl-d503-f4-6 tsucc rl-d503-f4-4 tsucc binpred_equals wff_atom wff_quant rl-d503-f4-6 rl-d503-f4-4 rl-d503-f5-8 rl-d503-g15 alpha_2 $.
$}

${
rl-d503-g78-h0 $e |- implies iff or rl-d503-v6-2 rl-d503-v6-3 implies not rl-d503-v6-2 rl-d503-v6-3 rl-d503-v6-0 $.
rl-d503-g78 $p |- rl-d503-v6-0 $= logbinopiff logbinopimplies rl-d503-f6-3 rl-d503-f6-2 wff_not wff_logbinop logbinopor rl-d503-f6-3 rl-d503-f6-2 wff_logbinop wff_logbinop rl-d503-f6-0 rl-d503-f6-2 rl-d503-f6-3 df-or rl-d503-g78-h0 ax-mp $.
$}

${
$d rl-d503-v4-7 rl-d503-v5-6 $.
$d rl-d503-v5-6 rl-d503-v6-0 $.
rl-d503-g87-h0 $e |- implies iff or rl-d503-v6-2 rl-d503-v6-3 implies not rl-d503-v6-2 rl-d503-v6-3 implies = rl-d503-v5-6 rl-d503-v4-7 iff rl-d503-v6-1 rl-d503-v6-0 $.
rl-d503-g87 $p |- implies forall rl-d503-v5-6 implies = rl-d503-v5-6 rl-d503-v4-7 rl-d503-v6-1 rl-d503-v6-0 $= rl-d503-f4-7 rl-d503-f5-6 rl-d503-f6-1 rl-d503-f6-0 logbinopimplies logbinopiff rl-d503-f6-0 rl-d503-f6-1 wff_logbinop rl-d503-f5-6 tvar rl-d503-f4-7 binpred_equals wff_atom wff_logbinop rl-d503-f6-2 rl-d503-f6-3 rl-d503-g87-h0 rl-d503-g78 all_elim3 $.
$}

${
$d rl-d503-v4-5 rl-d503-v5-12 $.
$d rl-d503-v4-5 rl-d503-v5-2 $.
$d rl-d503-v4-5 rl-d503-v5-3 $.
$d rl-d503-v4-8 rl-d503-v5-12 $.
$d rl-d503-v4-8 rl-d503-v5-2 $.
$d rl-d503-v4-8 rl-d503-v5-3 $.
rl-d503-g103 $p |- implies = rl-d503-v4-8 rl-d503-v4-5 forall rl-d503-v5-2 forall rl-d503-v5-12 forall rl-d503-v5-3 = S rl-d503-v4-8 S rl-d503-v4-5 $= rl-d503-f5-2 rl-d503-f4-8 rl-d503-f4-5 binpred_equals wff_atom rl-d503-f5-12 quant_all rl-d503-f5-3 quant_all rl-d503-f4-8 tsucc rl-d503-f4-5 tsucc binpred_equals wff_atom wff_quant wff_quant rl-d503-f4-5 rl-d503-f4-8 rl-d503-f5-3 rl-d503-f5-12 rl-d503-g62 alpha_2 $.
$}

${
$d rl-d503-v4-2 rl-d503-v5-13 $.
$d rl-d503-v4-2 rl-d503-v5-6 $.
$d rl-d503-v4-2 rl-d503-v5-8 $.
$d rl-d503-v4-8 rl-d503-v5-13 $.
$d rl-d503-v4-8 rl-d503-v5-6 $.
$d rl-d503-v4-8 rl-d503-v5-8 $.
rl-d503-g185-h0 $e |- = rl-d503-v4-2 rl-d503-v4-8 $.
rl-d503-g185 $p |- forall rl-d503-v5-13 forall rl-d503-v5-6 forall rl-d503-v5-8 = S rl-d503-v4-2 S rl-d503-v4-8 $= rl-d503-f4-2 rl-d503-f4-8 binpred_equals wff_atom rl-d503-f5-13 quant_all rl-d503-f5-6 quant_all rl-d503-f5-8 quant_all rl-d503-f4-2 tsucc rl-d503-f4-8 tsucc binpred_equals wff_atom wff_quant wff_quant wff_quant rl-d503-g185-h0 rl-d503-f4-8 rl-d503-f4-2 rl-d503-f5-13 rl-d503-f5-8 rl-d503-f5-6 rl-d503-g103 ax-mp $.
$}

$}
