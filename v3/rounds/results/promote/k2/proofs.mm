$c * + 0 < = BINOP BINPRED LOGBINOP QUANT S abundantnumber and arithsum arithterm beta between binomial composite congruent coprime cube deficientnumber divides divisorcount divisorsum eulerphi even exists factorial fermatnumber fibonacci forall gcdrel ge geomseries geomterm gt iff implies intabs intadd inteq intle intlt intmul intneg lcmrel le licertlower licertlowerstep licertupper licertupperstep lilower liupper lnlower lnqlower lnqupper lnupper logsum logsumstep logtail logterm maxrel mersenne minrel multiplicativeorder natdiff natminusrootle natne not nthrootexact nthrootlower nthrootupper or pellsolution perfectnumber perfectpower pntat positive pow prime primecount properdivides pythagorean qabs qadd qeq qle qlt qmul qneg quadraticresidue qvalid ratabsle ratabslt ratadd ratbetween ratle ratlt ratminusnatrootle ratsub remainder rhat seqat seqprod seqsum sqrtinterval sqrtlower sqrtupper square squarefree statement sumfoursquares sumtwosquares term valuation var wff |- $.
${
$( GENERATED FILE: edit formal/pa-plus-definitions.json and regenerate. Every logical assertion below is an acyclic explicit definition. Named theorem formulas have type statement and assert no theorem. $) $( Conservative number-theory and rational-estimate vocabulary for peano.mm. This file deliberately separates three kinds of declarations: 1. wff_* declarations add syntax only. 2. df-* declarations are explicit definitions of fresh predicates in terms of the old language or predicates defined earlier in this file. 3. flt-statement, goldbach-statement, pnt-statement, and riemann-von-koch-statement have type "statement", not "|-". They name formulas without asserting them as axioms or proved theorems. Natural numbers are the only objects. Rationals are represented by pairs (numerator, positive denominator). Finite sequences are represented with Goedel's beta relation. log and Li are represented by rational lower and upper certificates; no real-number type is added. $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# Metamath source file: axioms for Peano arithmetic #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( Copyright (GPL) 2004 Robert Solovay, PO Box 5949, Eugene OR, 97405 $) $( Comments welcome; email to: solovay at gmail dot com $) $( Version of 22-Jun-2021 $) $( Replaces prior version of 13-July-04 $) $( 22-Jun-2021 (Patrick Brosnan) - Add missing distinct variable constraints to pa_ax7 $) $( 7-Oct-2004 (N. Megill) - Minor fixes to conform to strict Metamath spec $) $( 11-Oct-2004 (N. Megill) - "$a implies" --> "$a |- implies" at line 224 $) $( 24-Jun-2006 (N. Megill) - Made label and math symbol names spaces disjoint, as required by the 24-Jun-2006 modification of the Metamath specification. Specifically, the labels binop, logbinop, binpred, and quant were changed to binop_, logbinop_, binpred_, and quant_ respectively. $) $( 11-Nov-2014 (N. Megill) - updated R. Solovay's email address $) $( This file is a mixture of two sorts of things: 1) Formal metamath axioms and supporting material. [$f and $d statements for example.] 2) Informal metamathematical arguments that show our axioms suffice to "do Peano in metamath". All our metamathematical arguments are quite constructive and certainly could be formalized in Primitive Recursive Arithmetic. $) $( We shall slightly deviate from the treatment in Appendix C of the metamath book. We assume that for each constant c an infinite subset of the variables is preassigned to that constant. In particular we will have a constant var. Among our other constants will be all the symbols of Peano arithmetic except the variables. The variables of the formal language of Peano Arithmetic will be identified with the variables attached to the constant symbol var. In this way each well formed formula or term of PA will *be* a certan metamath expression. $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# Syntax #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( The next set of axioms will give the inductive definition of terms. We will be using Polish notation in our formal development of the syntax of PA. $) $v s t u s0 s1 t0 t1 $.
 ts $f term s $.
 tt $f term t $.
 tu $f term u $.
 ts0 $f term s0 $.
 ts1 $f term s1 $.
 tt0 $f term t0 $.
 tt1 $f term t1 $.
 $v v x y z $.
 varv $f var v $.
 varx $f var x $.
 vary $f var y $.
 varz $f var z $.
 $( It is often possible to treat + and * in parallel. The following device allows us to do this. $) $v binop $.
 binop_ $f BINOP binop $.
 binop_plus $a BINOP + $.
 binop_times $a BINOP * $.
 tvar $a term v $.
 tzero $a term 0 $.
 tsucc $a term S s $.
 tbinop $a term binop s t $.
 $( The next set of axioms will give the inductive definition of wff $) $v logbinop $.
 logbinop_ $f LOGBINOP logbinop $.
 logbinopor $a LOGBINOP or $.
 logbinopand $a LOGBINOP and $.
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
 wff_quant $a wff quant v phi $.
 $( This completes our description of the syntactic categories of wff and term $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# "Correct" axioms #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( In the various sections of this file we will be adding various axioms [$a statements]. The crucial correctness property that they will have is the following: Consider a substitution instance of the axiom such that the only variables remaining in the instance [in either hypothesis or conclusion] are of type var. Then if all the hypotheses [$e statements] have the form |- phi [where phi is a theorem of PA] then the conclusion is also a theorem of PA. The verification that the various axioms we add are correct in this sense will be "left to the reader". Usually the proof that I have in mind is a semantic one based upon the consideration of models of PA. $) $( I will give a discussion at the end of this document as to why sticking with this correctness condition on axioms suffices to guarantee that only correct theorems of Peano arithmetic are proved. $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# Propositional logic #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( We follow closely the treatment in set.mm. We do have to change the axioms "into Polish". $) ax-1 $a |- implies phi implies psi phi $.
 ax-2 $a |- implies implies phi implies psi chi implies implies phi psi implies phi chi $.
 ax-3 $a |- implies implies not phi not psi implies psi phi $.
 $( Modus ponens: $) ${ min $e |- phi $.
 maj $e |- implies phi psi $.
 ax-mp $a |- psi $.
 $} bi1 $a |- implies iff phi psi implies phi psi $.
 bi2 $a |- implies iff phi psi implies psi phi $.
 bi3 $a |- implies implies phi psi implies implies psi phi iff phi psi $.
 df-an $a |- iff and phi psi not implies phi not psi $.
 df-or $a |- iff or phi psi implies not phi psi $.
 $( Equality axioms $) $( From here on out, I won't make an effort to cordinate labels between my axioms and those of set.mm $) eq-refl $a |- = t t $.
 eq-sym $a |- implies = s t = t s $.
 eq-trans $a |- implies and = s t = t u = s u $.
 eq-congr $a |- implies and = s0 s1 = t0 t1 iff binpred s0 t0 binpred s1 t1 $.
 $( The next two axioms were missing in the previous draft of peano.mm. They are definitely needed. $) eq-suc $a |- implies = s t = S s S t $.
 eq-binop $a |- implies and = s0 s1 = t0 t1 = binop s0 t0 binop s1 t1 $.
 $( Lemma 1 $) $( Lemma 1 of the 2004 version of this document was not needed in the subsequent development and has been deleted. I decided not to change the numbering of subsequent lemmas. $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# Free and bound variables; alpha equivalence #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( It will be useful to warm up with some familiar concepts. Let PHI be a well-formed formula of Peano arithmetic. Then Phi is a finite sequence of symbols, s_1 ... s_n. Following Shoenfield's treatment in "Mathematical Logic" we use the term "designator" for a sequence of symbols that is either a term or a wff. A basic result says that each s_i is the initial symbol of precisely one subsequence of s_1 ... s_n which is a designator. Suppose that s_i is a variable. We say that s_i is bound in PHI if there is a subformula of PHI containing s_i whose initial symbol is a quantifier and whose second symbol is the same variable as s_i. [Otherwise s_i is *free* in PHI.] If s_i is a bound variable, then there is a shortest subformula of PHI in which s_i is bound. The quantifier beginning this subformula is the quantifier that *binds* s_i. $) $( alpha equivalence $) $( Let Phi_1 and Phi_2 be well-formed formulas of PA. Say Phi_1 is s_1 ... s_n and Phi_2 is t_1 ... t_m. We say that Phi_1 and Phi_2 are alpha-equialent if: 1) n = m. 2) Let 1 <= i <= n. Then s_i is a constant iff t_i is; in that case, they are the *same* constant. 3) Let 1 <= i <= n. Suppose that s_i is a variable. [So t_i is a variable as well.] Then s_i is free in Phi_1 iff t_i is free in Phi_2. If s_i is free in Phi_1, then s_i = t_i. 4) Let 1 <= i <= n. Suppose that s_i is a variable that is bound in Phi_1. [It follows that t_i is a variable that is bound in Phi_2.] Let s_j be the quantifier that binds s_i. Then t_j is the quantifier that binds t_i. [This ends the definition of alpha-equivalence.] It is indeed true that alpha-equivalence is an equivalence relation. $) $( Trim formulas $) $( The following concept is non-standard. A well-formed formula of PA is *trim* if: 1) No variable occurs both free and bound in Phi. 2) Distinct quantifiers bind distinct variables. [So exists x exists x = x x is not trim since the two quantifiers both bind the variable x.] Clearly every formula is alpha-equivalent to some trim formula. Moreover, we can assume that the bound variables of this trim equivalent avoid some specified finite set of variables. $) $( Here is the next Lemma we are heading toward. We can add a finite number of correct axioms to our file so that once this is done, if Phi_1 and Phi_2 are alpha-equivalent formulas then [subject to the requirement that any pair of distinct variables appearing in Phi_1 or Phi_2 is declared disjoint] |- iff Phi_1 Phi_2 is a theorem of Metmath [i.e. follows from the given axioms]. In view of the remarks about trim formulas, we are reduced to the following special case: Phi_2 is trim and no bound variable of Phi_2 appears [free or bound] in Phi_1. We fix Phi_1 and Phi_2 subject to this restriction. We will develop the axioms we need in the course of the proof. Of course, the reader should verify that we could have specified them in advance. In particular the additional axioms we list will not depend on Phi_1 or Phi_2. $) $( Our proof strategy is as follows; To each subformula Psi of Phi_1, we shall attach a claim C(Psi) [which will also be a well-formed formula of PA]. We will prove in Metamath the various claims C(Psi). The construction of these proofs will be an inductive one [by induction on the length of the subformula, say]. From the claim C(Phi_1), the desired equivalence of Phi_1 and Phi_2 will easily follow. $) $( Weak alpha-equivalence $) $( Before describing the claims C(Psi), I need to introduce the notion of weak alpha-equivalence. Let Psi_1 and Psi_2 be two well-formed formulas of PA. Say Psi_1 is s_1 ... s_m and Psi_2 is t_1 ... t_n. Then Psi_1 and Psi_2 are weakly alpha equivalent iff: 1) m = n; 2) Let 1 <= i <= n. Then s_i is a constant iff t_i is; in that case, they are the *same* constant. 3) Let 1 <= i <= n. Suppose that s_i is a variable. [So t_i is a variable as well.] Then s_i is free in Psi_1 iff t_i is free in Psi_2. 3a) Let 1 <= i < j <= n. Suppose that s_i and s_j are variables free in Psi_1. [It follows that t_i and t_j are free variables in Psi_2.] Then s_i = s_j iff t_i = t_j. 4) Let 1 <= i <= n. Suppose that s_i is a variable that is bound in Psi_1. [It follows that t_i is a variable that is bound in Psi_2.] Let s_j be the quantifier that binds s_i. Then t_j is the quantifier that binds t_i. [This ends the definition of weak alpha-equivalence.] $) $( I need a pedantic fact: Proposition 2.1. Let Phi_1 = s_1,..., s_m and Phi_2 = t_1...t_m be as above. Let 1 <= i <= j <= m. Then s_i ... s_j is a term [formula] iff t_i ... t_j is. The proof is by induction on j - i and is straightforward. [It splits into cases according to what s_i is.] $) $( The following explains the importance of "weak alpha equivalence": Proposition 2.2. Let Psi_1 be a subformula of Phi_1, and Psi_2 the corresponding subformula of Phi_2. (Cf. the "pedantic fact" just above.) Then Psi_1 and Psi_2 are weakly alpha equivalent. Only clause 3a) of the definition of weak alpha equivalence requires discussion: Say Psi_1 occupies positions i ... j of Phi_1. Let i <= a < b <= j and let s_a and s_b be the same variable x. We suppose that s_a and s_b are free in Psi_1. We shall show that t_a = t_b. {This will prove one direction of the iff; the other direction is proved similarly.} If s_a and s_b are both free in Phi_1 then our claim is clear since Phi_1 and Phi_2 are alpha equivalent. If not, let Theta_1 be the smallest subformula of Phi_1 in which one of s_a and s_b is bound. Then both s_a and s_b are bound by the quantifer that begins Theta_1. Let Theta_2 be the subformula of Phi_2 that corresponds to Theta_1. Using the alpha equivalence of Phi_1 and Phi_2 we see that both t_a and t_b are bound by the quantifer that begins Theta_2. Hence t_a = t_b. $) $( We are now able to begin the definition of C(Psi_1) for Psi_1 a subformula of Phi_1. It will have the form implies H(Psi_1) iff Psi_1 Psi_2 where Psi_2 is the subformula of Phi_2 that corresponds to Psi_1. It remains to describe H(Psi_1): Let w be a variable that does not appear [free or bound] in either Phi_1 or Phi_2. Let x_1 ... x_r be the free variables appearing in Psi_1 [listed without repetitions]. Because Psi_1 is weakly alpha equivalent to Psi_2, we can define a bijection between the free variables of Psi_1 and those of Psi_2 thus. If x_i appears freely in position j of Psi_1 then the corresponding free variable of Psi_2, say y_i, appears in position j of Psi_2. H(Psi_1) is the conjunction of the following equalities: 1) = w w ; 2) = x_i y_i (for i = 1 ... r). This completes our description of C(Psi_1). $) $( Consider first C(Phi_1). Because Phi_1 is alpha equivalent to Phi_2, H(Phi_1) is the conjunction of equalities of the form = a a . Hence Metamath can prove H(Phi_1) and can see that C(Phi_1) is equivalent to the equivalence: iff Phi_1 Phi_2 $) $( So it will be sufficient to see that Metamath [after enrichment with some additional correct axioms] can prove C(Psi_1) for every subformula Psi_1 of Phi_1. The proof of this proceeds by induction on the length of Psi_1. If Psi_1 is atomic, our claim is easily proved using the equality axioms. The cases when Psi_1 is built up from smaller formulas using propositional connectives are easily handled since Metamath knows propositional logic. $) $( It remains to consider the case when Psi_1 has the form Q x Chi_1 where Q is a quantifier. It is clear that Psi_2 has the form Q y Chi_2 [where Chi_2 is the subformula of Phi_2 that corresponds to Chi_1]. We will consider two cases; Case A: x = y; Case B: x != y. $) $( To handle Case A we adjoin the following axiom [which the reader should verify is correct]. $) ${ $d phi x $.
 alpha_hyp1 $e |- implies phi iff psi chi $.
 alpha_1 $a |- implies phi iff quant x psi quant x chi $.
 $} $( We apply this axiom with H(Psi_1) in the role of phi and Q in the role of quant. Chi_1 is in the role of psi and Chi_2 is in the role of chi. To see that the needed instance of alpha_hyp1 holds, note that H(Chi_1) is either H(Psi_1) [up to a possible rearrangement of conjuncts] or the conjunction of H(Psi_1) with the conjunct = x x So our needed instance follows from C(Chi_1), equality axioms and propositional logic $) $( We turn to case B. It is worthwhile to remind the reader that Phi_2 has been chosen so that no bound variable of Phi_2 appears either free or bound in Phi_1. Proposition 2.3. y does not appear [free or bound] in Psi_1. x does not appear [free or bound] in Psi_2. Proof: y appears bound in Psi_2. Hence it doesn't even appear [free or bound] in Phi_1. Suppose that x appears in Psi_2. Then this appearence must be free in Phi_2. {Otherwise, x would not appear in Phi_1 but it is the second symbol of Psi_1.} So at the same spot in Psi_1 x also appears, and this occurrence is free in Phi_1. {This follows from the fact that Phi_1 and Phi_2 are alpha equivalent.} But clearly this occurrence of x in Psi_1 will be bound by the quantifier that starts Psi_1. Contradiction! $) $( Proposition 2.3 has the following immediate consequence: Proposition 2.4: Neither of the variables x or y occurs in H(Psi_1). Also it is easy to check that [up to propositional logic] H(Chi_1) is either H(Psi_1) or the conjunction of H(Psi_1) with = x y It follows that from C(Chi_1) one can deduce [using propositonal logic] the following: (A) implies H(Psi_1) implies = x y iff Chi_1 Chi_2 $) $( Next we introduce the following Metamath axiom [which the reader should verify is correct] $) ${ $d phi x $.
 alpha_hyp2 $e |- implies phi chi $.
 alpha_2 $a |- implies phi forall x chi $.
 $} $( Using this axiom we can deduce from (A) and Proposition 2.4 the following: (B) implies H(Psi_1) forall x forall y implies = x y iff Chi_1 Chi_2 $) $( We need to introduce another axiom [which the reader should verify is correct] $) ${ $d phi y $.
 $d psi x $.
 $d x y $.
 alpha_3 $a |- implies forall x forall y implies = x y iff phi psi iff quant x phi quant y psi $.
 $} $( From this axiom, (B) and Proposition 2.3 we easily deduce: (C) implies H(Psi_1) iff Psi_1 Psi_2 which is C(Psi_1) $) $( The following lemma should now be clear to the reader: Lemma 2. Let Phi and Phi* be alpha equivalent formulas of PA. Then using the axioms so far introduced, we can prove in Metamath the sequence |- iff Phi_1 Phi_2 from the disjointness assumption that all the distinct variables appearing in Phi_1 or Phi_2 are asserted to be distinct in a $d assumption. $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# Axioms and inference rules of predicate logic #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( Our next task is to prove the rule of inference and the axiom associated to the "forall" quantifier. $) $( Let's start with the rule of inference. We have to show that if |- implies phi chi and phi does not contain x free then also |- implies phi forall x chi. But this is easy. In view of what we have just shown, it is ok to replace phi by an alpha-equivalent formula that does not contain x at all. {In both our hypothesis and conclusion.} But then we just need to invoke the axiom alpha_2. $) $( We now turn to the axiom of "forall elimination". To state it we introduce the familiar notion of substituting a term for the free occurrences of a variable. So let phi be a formula, x a variable and t a term. By phi[t/x] we mean the formula obtained by simultaneously replacing each free occurrence of x in phi by a copy of the term t. {A more rigorous definition would proceed by induction on the structure of phi.} We say that t is substitutable for x at the free occurrence of x in phi [or just "substitutable" if we are being terse] if no variable occuring in t falls under the scope of any quantifer of phi. {Again, I am presuming this notion known; otherwise, I'd be more careful with this definition.} The final group of axioms of predicate calculus that we need to derive have the following form: (*) implies forall x phi phi[t/x] **where** t is substitutable for x in phi. Our next step is to show that it suffices to prove the following special case of this axiom. phi x and t satisfy the following three conditions: (1) The variable x does not appear in the term t. (2) No bound variable of phi appears in t. (3) The variable x does not appear bound in phi. We can see this as follows. We can clearly find a formula forall y psi which is alpha equivalent to forall x phi such that: (1') The variable y does not appear in the term t; (2') No bound variable of psi appears in t; (3') The variable y does not appear bound in psi. Using the fact that t is substitutable for x in phi we easily see that phi[t/x] is alpha equivalent to psi[t/y]. It follows that (*) is alpha-equivalent to: (**) implies forall y psi psi[t/y] Hence Metamath can prove the equivalence of (*) and (**). But in view of (1') through (3'), the instance (**) of for all elimination meets our additional requirements (1) through (3). In the remainder of our discussion we shall assume then that phi, x and t meet the requirements (1) through (3). Note that it follows from (2) that t is substitutable for x in phi. [N.B. We cannot assume that the variables appearing in t do not appear in phi.] Here is the key idea of our approach: The formula phi[t/x] (under the hypotheses (1) -- (3) just given) is equivalent to: forall x implies = x t phi $) $( We start by adding the following [correct!] axiom $) ${ $d x t $.
 all_elim $a |- implies forall x phi forall x implies = x t phi $.
 $} $( Using this axiom we can reduce our proof that Metamath proves all instances of "all elimination" to the following lemma: Lemma 3. Let t be a term of PA and phi a formula of PA. We assume: 1) The variable x does not occur in t; 2) No bound variable of phi appears in t. 3) The variable x does not occur bound in phi. Then [after adding finitely many additional correct axioms whose choice does not depend on phi] we can prove in Metamath: |- iff forall x implies = x t phi phi[t/x] $) $( We shall need a preliminary result: Proposition 3.1 Let phi t and x obey our standing hypotheses 1) -- 3). Let psi be a subformula of phi. Then [after adding finitely many additional correct axioms whose choice does not depend on phi] we can prove in Metamath: |- implies = x t iff psi psi[t/x] The construction of such proofs [like many previous arguments] is by induction on the tree of subformulas of phi. $) $( The first case is when psi is atomic. This case is easily handled using the equality axioms. The second case is when the principal connective of psi is a propositional connective. This case follows easily using propositional logic from our inductive hypotheses concerning the subformulas of psi. $) $( The final case is when the principal connective of psi is a quantifier. This case is handled using the following axiom: $) ${ $d x y $.
 $d y t $.
 all_elim_hyp2 $e |- implies = x t iff phi chi $.
 all_elim2 $a |- implies = x t iff quant y phi quant y chi $.
 $} $( The proof of Proposition 3.1 is now complete. We apply it to phi and get that Metamath proves: |- implies = x t iff phi phi[t/x] Here phi and t stand for the particular wff and term of t under discussion and are not literal metavariables of Metamath. We also know at this point that Metamath proves: |- implies forall x phi forall x implies = x t phi We would be done if we could prove in Metamath: |- implies forall x implies = x t phi phi[t/x] But this will follow easily from the next axiom [which is inelegant but correct]. $) ${ $d x chi $.
 $d x t $.
 all_elim3_hyp1 $e |- implies = x t iff phi chi $.
 all_elim3 $a |- implies forall x implies = x t phi chi $.
 $} $( This completes our discussion of "forall-elimination". $) $( It is time to introduce the definition of the "exists" quantifier $) exists_def $a |- iff exists x phi not forall x not phi $.
 $( Of course, the axiom and rule of inference for "exists" follow from this definition and the corresponding inference rule or axiom scheme for "forall". $) $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# The non-logical axioms of Peano Arithmetic #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( At this point, we know that Metamath can prove any logically valid wff of PA. It remains to add the axioms of PA. $) $( First we give the particular axioms of PA. Then we discuss the induction scheme $) pa_ax1 $a |- not = 0 S x $.
 pa_ax2 $a |- implies = S x S y = x y $.
 pa_ax3 $a |- = x + x 0 $.
 pa_ax4 $a |- = S + x y + x S y $.
 pa_ax5 $a |- = 0 * x 0 $.
 pa_ax6 $a |- = + * x y x * x S y $.
 ${ $d z x $.
 $d z y $.
 pa_ax7 $a |- iff < x y exists z = y + x S z $.
 $} $( It suffices to give the induction axiom for the case when phi does not contain x free. For the usual form of the axiom follows from this special case by first order logic. $) ${ $d phi x $.
 $d x y $.
 induction $a |- implies and forall y implies = y 0 phi forall x implies forall y implies = y x phi forall y implies = y S x phi forall x forall y implies = y x phi $.
 $} $( #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# Discussion of correctness #*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*#*# $) $( Let's agree that when I say "Metamath proves PHI" I mean "Metamath" enriched with all the preceding axioms in this document. The issue is the following. For what formulas Phi is there a proof in Metamath from no $e type assumptions of the sequencce |- Phi. (Recall that I am identifying the well-formed formulas of Peano with certain of the Metamath strings of symbols. This is done by identifying the object variables of our language with the metavariables of type var.) The claim is that these are precisely those Phi which are theorems of the usual formulation of Peano Arithmetic. One direction should be clear by this point. We have developed the first order predicate calculus within Metamath and included the usual axioms of Peano arithmetic [or equivalents]. So any theorem of Peano Arithmetic [as usually formulated] can be proved in Metamath. To go in the other direction, suppose that there is a proof in Metamath of |- Phi. So the final line of the proof contains only variables of type var. But there might well be variables of other kinds in the body of the proof. For example, there might be a variable phi of kind wff. The critical such variables are those that appear in lines of the proof beginning with |-. What we do is replace such variables (of kind different than var) [one by one] by sequences of constants of the same type. (So phi might be replaced by the three symbol string "= 0 0".) It is not hard to see that after this substitution the result can be massaged to a correct proof. There are two points to notice. a) Since the string by which we replaced the variable contains no variables itself the process converges and no disjointness conditions [$d restrictions] are violated. b) We may have to add a trivial few lines to prove the "type assertion". In our example, the line "wff phi" will be replaced by the line "wff = 0 0". This line is no longer immediate but must be proved by a four line argument. At the end, there results a proof where all the lines that begin with "|-" contain only variables of type var. But now our correctness assumptions allow us to verify step by step that each such line is a theorem of Peano arithmetic. $) $( For Emacs $) $( Local Variables: $) $( eval:'(show-paren-mode t) $) $( End: $) $( ############################################################################## Additional metavariables ############################################################################## $) $v a b c d e f g h i j k l m n p q r $.
 ta $f term a $.
 tb $f term b $.
 tc $f term c $.
 td $f term d $.
 te $f term e $.
 tf $f term f $.
 tg $f term g $.
 th $f term h $.
 ti $f term i $.
 tj $f term j $.
 tk $f term k $.
 tl $f term l $.
 tm $f term m $.
 tn $f term n $.
 tp $f term p $.
 tq $f term q $.
 tr $f term r $.
 $v x0 x1 x2 x3 x4 x5 x6 x7 x8 x9 x10 x11 x12 x13 x14 x15 $.
 varx0 $f var x0 $.
 varx1 $f var x1 $.
 varx2 $f var x2 $.
 varx3 $f var x3 $.
 varx4 $f var x4 $.
 varx5 $f var x5 $.
 varx6 $f var x6 $.
 varx7 $f var x7 $.
 varx8 $f var x8 $.
 varx9 $f var x9 $.
 varx10 $f var x10 $.
 varx11 $f var x11 $.
 varx12 $f var x12 $.
 varx13 $f var x13 $.
 varx14 $f var x14 $.
 varx15 $f var x15 $.
 $v theta $.
 wff_theta $f wff theta $.
 $( ############################################################################## Syntax ############################################################################## $) statement_of $a statement theta $.
 wff_le $a wff le a b $.
 wff_divides $a wff divides a b $.
 wff_prime $a wff prime a $.
 wff_even $a wff even a $.
 wff_beta $a wff beta a b c d $.
 wff_pow $a wff pow a b c $.
 wff_primecount $a wff primecount a b $.
 wff_ratle $a wff ratle a b c d $.
 wff_ratlt $a wff ratlt a b c d $.
 wff_ratadd $a wff ratadd a b c d e f $.
 wff_ratsub $a wff ratsub a b c d e f $.
 wff_logterm $a wff logterm a b c d $.
 wff_logsumstep $a wff logsumstep a b c d e f $.
 wff_logsum $a wff logsum a b c d $.
 wff_logtail $a wff logtail a b c d $.
 wff_lnlower $a wff lnlower a b c $.
 wff_lnupper $a wff lnupper a b c $.
 wff_lnqlower $a wff lnqlower a b c d $.
 wff_lnqupper $a wff lnqupper a b c d $.
 wff_licertlowerstep $a wff licertlowerstep a b c d e f $.
 wff_licertupperstep $a wff licertupperstep a b c d e f $.
 wff_licertlower $a wff licertlower a b c d $.
 wff_licertupper $a wff licertupper a b c d $.
 wff_lilower $a wff lilower a b c $.
 wff_liupper $a wff liupper a b c $.
 wff_pntat $a wff pntat a b c $.
 wff_natminusrootle $a wff natminusrootle a b c d e f g $.
 wff_ratminusnatrootle $a wff ratminusnatrootle a b c d e f g $.
 wff_rhat $a wff rhat a b $.
 $( ############################################################################## Elementary explicit definitions ############################################################################## $) df-le $a |- iff le a b or < a b = a b $.
 ${ $d x0 a $.
 $d x0 b $.
 df-divides $a |- iff divides a b exists x0 = b * a x0 $.
 $} ${ $d x0 a $.
 df-prime $a |- iff prime a and < S 0 a forall x0 implies divides x0 a or = x0 S 0 = x0 a $.
 $} ${ $d x0 a $.
 df-even $a |- iff even a exists x0 = a + x0 x0 $.
 $} $( beta B C I V means that V is the remainder of B modulo 1 + (I + 1) C. It is an old-language formula and is the sequence-coding primitive used by every recursive relation below. $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 df-beta $a |- iff beta a b c d and < d S * S c b exists x0 = a + * x0 S * S c b d $.
 $} $( pow A N R is the graph of natural exponentiation. The beta-coded sequence starts at 1 and each next entry is the previous entry multiplied by A. $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-pow $a |- iff pow a b c exists x3 exists x4 and beta x3 x4 0 S 0 and beta x3 x4 b c forall x0 implies < x0 b exists x1 exists x2 and beta x3 x4 x0 x1 and beta x3 x4 S x0 x2 = x2 * x1 a $.
 $} $( primecount X N says N is pi(X), counting primes not exceeding X. The beta-coded counter starts at zero and increments exactly when S(I) is prime. $) ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-primecount $a |- iff primecount a b exists x3 exists x4 and beta x3 x4 0 0 and beta x3 x4 a b forall x0 implies < x0 a exists x1 exists x2 and beta x3 x4 x0 x1 and beta x3 x4 S x0 x2 and implies prime S x0 = x2 S x1 implies not prime S x0 = x2 x1 $.
 $} $( ############################################################################## Nonnegative rational arithmetic A rational is represented by A/B with B > 0. Fractions need not be reduced. ############################################################################## $) df-ratle $a |- iff ratle a b c d and < 0 b and < 0 d le * a d * c b $.
 df-ratlt $a |- iff ratlt a b c d and < 0 b and < 0 d < * a d * c b $.
 df-ratadd $a |- iff ratadd a b c d e f and < 0 b and < 0 d and < 0 f = * e * b d * f + * a d * c b $.
 df-ratsub $a |- iff ratsub a b c d e f ratadd c d e f a b $.
 $( ############################################################################## Rational certificates for the natural logarithm For X = M + 1, put z = M / (X + 1). The identity log X = 2 sum_{k >= 0} z^(2k+1) / (2k+1) has positive terms. logsum is a rational partial sum and logtail is the elementary geometric upper bound 2 z^(2K+1) / ((2K+1)(1-z^2)). Thus lnlower and lnupper are arithmetically checkable rational cuts. ############################################################################## $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x1 x2 $.
 df-logterm $a |- iff logterm a b c d exists x0 exists x1 exists x2 and = a S x0 and pow x0 S + b b x1 and pow S a S + b b x2 and < 0 d = * c * x2 S + b b * d * S S 0 x1 $.
 $} $( One rational-accumulator step. B/C and D/E are beta codes for numerator and denominator sequences; F is the current index. $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x0 e $.
 $d x0 f $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x1 e $.
 $d x1 f $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x2 e $.
 $d x2 f $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x3 e $.
 $d x3 f $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x4 e $.
 $d x4 f $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x5 e $.
 $d x5 f $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-logsumstep $a |- iff logsumstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and logterm a f x4 x5 ratadd x0 x1 x4 x5 x2 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-logsum $a |- iff logsum a b c d exists x1 exists x2 exists x3 exists x4 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 b c and beta x3 x4 b d forall x0 implies < x0 b logsumstep a x1 x2 x3 x4 x0 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-logtail $a |- iff logtail a b c d exists x0 exists x1 exists x2 exists x3 and = a S x0 and pow x0 S + b b x1 and pow S a S + b b x2 and = * S a S a + * x0 x0 x3 and < 0 d = * c * * x2 S + b b x3 * d * * S S 0 x1 * S a S a $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x1 x2 $.
 df-lnlower $a |- iff lnlower a b c exists x0 exists x1 exists x2 and logsum a x0 x1 x2 ratlt b c x1 x2 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x6 a $.
 $d x6 b $.
 $d x6 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x0 x6 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x1 x6 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x2 x6 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x3 x6 $.
 $d x4 x5 $.
 $d x4 x6 $.
 $d x5 x6 $.
 df-lnupper $a |- iff lnupper a b c exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 exists x6 and logsum a x0 x1 x2 and logtail a x0 x3 x4 and ratadd x1 x2 x3 x4 x5 x6 ratlt x5 x6 b c $.
 $} $( Bounds for log(A/B) = log A - log B. These are only used at rational partition points A/B >= 2, so the nonnegative rational subtraction relation is sufficient. $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-lnqlower $a |- iff lnqlower a b c d exists x0 exists x1 exists x2 exists x3 and lnlower a x0 x1 and lnupper b x2 x3 ratsub x0 x1 x2 x3 c d $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-lnqupper $a |- iff lnqupper a b c d exists x0 exists x1 exists x2 exists x3 and lnupper a x0 x1 and lnlower b x2 x3 ratsub x0 x1 x2 x3 c d $.
 $} $( ############################################################################## Rational lower and upper certificates for Li(X) = integral_2^X dt/log(t) A positive mesh M gives the uniform rational partition 2, 2 + 1/M, ..., X. Since 1/log(t) decreases for t >= 2, right endpoints give lower rectangles and left endpoints give upper rectangles. The step predicates accumulate these rational rectangles in beta-coded numerator/denominator sequences. Existence of increasingly fine certificates defines the strict rational lower and upper cuts of Li(X), entirely inside natural-number arithmetic. ############################################################################## $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x0 e $.
 $d x0 f $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x1 e $.
 $d x1 f $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x2 e $.
 $d x2 f $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x3 e $.
 $d x3 f $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x4 e $.
 $d x4 f $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x5 e $.
 $d x5 f $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-licertlowerstep $a |- iff licertlowerstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and lnqupper + * S S 0 a S f a x4 x5 ratadd x0 x1 x5 * a x4 x2 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x0 e $.
 $d x0 f $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x1 e $.
 $d x1 f $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x2 e $.
 $d x2 f $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x3 e $.
 $d x3 f $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x4 e $.
 $d x4 f $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x5 e $.
 $d x5 f $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-licertupperstep $a |- iff licertupperstep a b c d e f exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 and beta b c f x0 and beta d e f x1 and beta b c S f x2 and beta d e S f x3 and lnqlower + * S S 0 a f a x4 x5 ratadd x0 x1 x5 * a x4 x2 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-licertlower $a |- iff licertlower a b c d exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and = a + S S 0 x0 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 * x0 b c and beta x3 x4 * x0 b d forall x5 implies < x5 * x0 b licertlowerstep b x1 x2 x3 x4 x5 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-licertupper $a |- iff licertupper a b c d exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and = a + S S 0 x0 and beta x1 x2 0 0 and beta x3 x4 0 S 0 and beta x1 x2 * x0 b c and beta x3 x4 * x0 b d forall x5 implies < x5 * x0 b licertupperstep b x1 x2 x3 x4 x5 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x1 x2 $.
 df-lilower $a |- iff lilower a b c exists x0 exists x1 exists x2 and licertlower a x0 x1 x2 ratlt b c x1 x2 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x1 x2 $.
 df-liupper $a |- iff liupper a b c exists x0 exists x1 exists x2 and licertupper a x0 x1 x2 ratlt x1 x2 b c $.
 $} $( ############################################################################## Rational pointwise estimates for PNT and the von Koch RH criterion ############################################################################## $) $( pntat X E D means | pi(X) log(X) / X - 1 | < E/D, certified using rational lower and upper cuts for log(X). The definition contains only cross-multiplied natural-number inequalities. $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-pntat $a |- iff pntat a b c exists x0 exists x1 exists x2 exists x3 exists x4 and < 0 b and < 0 c and primecount a x0 and lnlower a x1 x2 and lnupper a x3 x4 and < * c * x0 x3 * + c b * a x4 < * c * a x2 + * c * x0 x1 * b * a x2 $.
 $} $( The next two predicates remove square roots by squaring nonnegative rational inequalities. Respectively they certify max(N - A/B, 0) <= C sqrt(X) G/H max(A/B - N, 0) <= C sqrt(X) G/H. $) ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x0 e $.
 $d x0 f $.
 $d x0 g $.
 df-natminusrootle $a |- iff natminusrootle a b c d e f g and < 0 c and < 0 g or le * a c b exists x0 and = * a c + b x0 le * * x0 x0 * g g * * * d d e * * f f * c c $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x0 e $.
 $d x0 f $.
 $d x0 g $.
 df-ratminusnatrootle $a |- iff ratminusnatrootle a b c d e f g and < 0 c and < 0 g or le b * a c exists x0 and = b + * a c x0 le * * x0 x0 * g g * * * d d e * * f f * c c $.
 $} $( rhat X C is the rational-certificate form of | pi(X) - Li(X) | <= C sqrt(X) log(X). A lower Li certificate handles pi(X)-Li(X), an upper Li certificate handles Li(X)-pi(X), and a lower log certificate makes both inequalities entirely rational. Existentially tightening the cuts recovers the usual bound. $) ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x5 a $.
 $d x5 b $.
 $d x6 a $.
 $d x6 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x0 x6 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x1 x6 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x2 x6 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x3 x6 $.
 $d x4 x5 $.
 $d x4 x6 $.
 $d x5 x6 $.
 df-rhat $a |- iff rhat a b exists x0 exists x1 exists x2 exists x3 exists x4 exists x5 exists x6 and primecount a x0 and lilower a x1 x2 and liupper a x3 x4 and lnlower a x5 x6 and natminusrootle x0 x1 x2 b a x5 x6 ratminusnatrootle x0 x3 x4 b a x5 x6 $.
 $} $( ############################################################################## Named formulas These declarations have type "statement". In particular, none has a conclusion beginning with "|-", so no conjecture is silently added as an axiom or as an already proved theorem. ############################################################################## $) $( Fermat's Last Theorem: for exponent N > 2 and positive A,B,C, A^N + B^N is not C^N. $) flt-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 forall x5 forall x6 implies and < S S 0 x0 and < 0 x1 and < 0 x2 and < 0 x3 and pow x1 x0 x4 and pow x2 x0 x5 pow x3 x0 x6 not = + x4 x5 x6 $.
 $( Strong Goldbach conjecture: every even N > 2 is the sum of two primes. $) goldbach-statement $a statement forall x0 implies and < S S 0 x0 even x0 exists x1 exists x2 and prime x1 and prime x2 = x0 + x1 x2 $.
 $( Prime Number Theorem without limit or asymptotic notation: for every positive rational E/D there is N >= 2 such that every X >= N satisfies |pi(X) log(X)/X - 1| < E/D. $) pnt-statement $a statement forall x0 forall x1 implies and < 0 x0 < 0 x1 exists x2 and le S S 0 x2 forall x3 implies le x2 x3 pntat x3 x0 x1 $.
 $( von Koch's equivalent form of the Riemann Hypothesis, with Big-O expanded: there are natural C > 0 and N >= 2 such that for every X >= N, |pi(X)-Li(X)| <= C sqrt(X) log(X). rhat eliminates sqrt and all real quantities using squared natural inequalities and rational cuts. $) riemann-von-koch-statement $a statement exists x0 exists x1 and < 0 x0 and le S S 0 x1 forall x2 implies le x1 x2 rhat x2 x0 $.
 $( Fresh high-level predicate syntax. $) wff_natne $a wff natne a b $.
 wff_positive $a wff positive a $.
 wff_ge $a wff ge a b $.
 wff_gt $a wff gt a b $.
 wff_between $a wff between a b c $.
 wff_natdiff $a wff natdiff a b c $.
 wff_minrel $a wff minrel a b c $.
 wff_maxrel $a wff maxrel a b c $.
 wff_properdivides $a wff properdivides a b $.
 wff_composite $a wff composite a $.
 wff_coprime $a wff coprime a b $.
 wff_gcdrel $a wff gcdrel a b c $.
 wff_lcmrel $a wff lcmrel a b c $.
 wff_congruent $a wff congruent a b c $.
 wff_remainder $a wff remainder a b c $.
 wff_square $a wff square a $.
 wff_cube $a wff cube a $.
 wff_sumtwosquares $a wff sumtwosquares a $.
 wff_sumfoursquares $a wff sumfoursquares a $.
 wff_pythagorean $a wff pythagorean a b c $.
 wff_pellsolution $a wff pellsolution a b c $.
 wff_quadraticresidue $a wff quadraticresidue a b $.
 wff_squarefree $a wff squarefree a $.
 wff_valuation $a wff valuation a b c $.
 wff_perfectpower $a wff perfectpower a $.
 wff_multiplicativeorder $a wff multiplicativeorder a b c $.
 wff_mersenne $a wff mersenne a b $.
 wff_fermatnumber $a wff fermatnumber a b $.
 wff_seqat $a wff seqat a b c d $.
 wff_seqsum $a wff seqsum a b c d $.
 wff_seqprod $a wff seqprod a b c d $.
 wff_factorial $a wff factorial a b $.
 wff_fibonacci $a wff fibonacci a b $.
 wff_binomial $a wff binomial a b c $.
 wff_arithterm $a wff arithterm a b c d $.
 wff_geomterm $a wff geomterm a b c d $.
 wff_arithsum $a wff arithsum a b c d $.
 wff_geomseries $a wff geomseries a b c d $.
 wff_divisorcount $a wff divisorcount a b $.
 wff_divisorsum $a wff divisorsum a b $.
 wff_eulerphi $a wff eulerphi a b $.
 wff_perfectnumber $a wff perfectnumber a $.
 wff_abundantnumber $a wff abundantnumber a $.
 wff_deficientnumber $a wff deficientnumber a $.
 wff_inteq $a wff inteq a b c d $.
 wff_intle $a wff intle a b c d $.
 wff_intlt $a wff intlt a b c d $.
 wff_intadd $a wff intadd a b c d e f $.
 wff_intmul $a wff intmul a b c d e f $.
 wff_intneg $a wff intneg a b c d $.
 wff_intabs $a wff intabs a b c $.
 wff_qvalid $a wff qvalid a b c $.
 wff_qeq $a wff qeq a b c d e f $.
 wff_qle $a wff qle a b c d e f $.
 wff_qlt $a wff qlt a b c d e f $.
 wff_qadd $a wff qadd a b c d e f g h i $.
 wff_qmul $a wff qmul a b c d e f g h i $.
 wff_qneg $a wff qneg a b c d e f $.
 wff_qabs $a wff qabs a b c d e $.
 wff_ratbetween $a wff ratbetween a b c d e f $.
 wff_ratabsle $a wff ratabsle a b c d e f $.
 wff_ratabslt $a wff ratabslt a b c d e f $.
 wff_sqrtlower $a wff sqrtlower a b c $.
 wff_sqrtupper $a wff sqrtupper a b c $.
 wff_sqrtinterval $a wff sqrtinterval a b c d e $.
 wff_nthrootlower $a wff nthrootlower a b c d $.
 wff_nthrootupper $a wff nthrootupper a b c d $.
 wff_nthrootexact $a wff nthrootexact a b c d $.
 $( Conservative explicit definitions. $) df-natne $a |- iff natne a b not = a b $.
 df-positive $a |- iff positive a < 0 a $.
 df-ge $a |- iff ge a b le b a $.
 df-gt $a |- iff gt a b < b a $.
 df-between $a |- iff between a b c and le a b le b c $.
 df-natdiff $a |- iff natdiff a b c = a + b c $.
 df-minrel $a |- iff minrel a b c or and le a b = c a and le b a = c b $.
 df-maxrel $a |- iff maxrel a b c or and le a b = c b and le b a = c a $.
 df-properdivides $a |- iff properdivides a b and divides a b < a b $.
 ${ $d x0 a $.
 $d x1 a $.
 $d x0 x1 $.
 df-composite $a |- iff composite a exists x0 exists x1 and < S 0 x0 and < S 0 x1 = a * x0 x1 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 df-coprime $a |- iff coprime a b forall x0 implies and divides x0 a divides x0 b = x0 S 0 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 df-gcdrel $a |- iff gcdrel a b c and divides c a and divides c b forall x0 implies and divides x0 a divides x0 b divides x0 c $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 df-lcmrel $a |- iff lcmrel a b c and divides a c and divides b c forall x0 implies and divides a x0 divides b x0 divides c x0 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x0 x1 $.
 df-congruent $a |- iff congruent a b c and positive c exists x0 exists x1 = + a * c x0 + b * c x1 $.
 $} df-remainder $a |- iff remainder a b c and < c b congruent a c b $.
 ${ $d x0 a $.
 df-square $a |- iff square a exists x0 = a * x0 x0 $.
 $} ${ $d x0 a $.
 df-cube $a |- iff cube a exists x0 = a * * x0 x0 x0 $.
 $} ${ $d x0 a $.
 $d x1 a $.
 $d x0 x1 $.
 df-sumtwosquares $a |- iff sumtwosquares a exists x0 exists x1 = a + * x0 x0 * x1 x1 $.
 $} ${ $d x0 a $.
 $d x1 a $.
 $d x2 a $.
 $d x3 a $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-sumfoursquares $a |- iff sumfoursquares a exists x0 exists x1 exists x2 exists x3 = a + * x0 x0 + * x1 x1 + * x2 x2 * x3 x3 $.
 $} df-pythagorean $a |- iff pythagorean a b c = + * a a * b b * c c $.
 df-pellsolution $a |- iff pellsolution a b c = * b b + S 0 * a * c c $.
 ${ $d x0 a $.
 $d x0 b $.
 df-quadraticresidue $a |- iff quadraticresidue a b and positive b exists x0 congruent * x0 x0 a b $.
 $} ${ $d x0 a $.
 df-squarefree $a |- iff squarefree a forall x0 implies divides * x0 x0 a = x0 S 0 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x0 x1 $.
 df-valuation $a |- iff valuation a b c and prime a and positive b exists x0 exists x1 and pow a c x0 and pow a S c x1 and divides x0 b not divides x1 b $.
 $} ${ $d x0 a $.
 $d x1 a $.
 $d x0 x1 $.
 df-perfectpower $a |- iff perfectpower a exists x0 exists x1 and < S 0 x0 and < S 0 x1 pow x0 x1 a $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x1 x2 $.
 df-multiplicativeorder $a |- iff multiplicativeorder a b c and < S 0 b and coprime a b and < 0 c and exists x0 and pow a c x0 congruent x0 S 0 b forall x1 implies and < 0 x1 < x1 c exists x2 and pow a x1 x2 not congruent x2 S 0 b $.
 $} ${ $d x0 a $.
 $d x0 b $.
 df-mersenne $a |- iff mersenne a b exists x0 and pow S S 0 b x0 = x0 S a $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x0 x1 $.
 df-fermatnumber $a |- iff fermatnumber a b exists x0 exists x1 and pow S S 0 b x0 and pow S S 0 x0 x1 = a S x1 $.
 $} df-seqat $a |- iff seqat a b c d beta a b c d $.
 ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-seqsum $a |- iff seqsum a b c d exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 c d forall x2 implies < x2 c exists x3 exists x4 exists x5 and seqat a b x2 x3 and seqat x0 x1 x2 x4 and seqat x0 x1 S x2 x5 = x5 + x4 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x4 a $.
 $d x4 b $.
 $d x4 c $.
 $d x4 d $.
 $d x5 a $.
 $d x5 b $.
 $d x5 c $.
 $d x5 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-seqprod $a |- iff seqprod a b c d exists x0 exists x1 and seqat x0 x1 0 S 0 and seqat x0 x1 c d forall x2 implies < x2 c exists x3 exists x4 exists x5 and seqat a b x2 x3 and seqat x0 x1 x2 x4 and seqat x0 x1 S x2 x5 = x5 * x4 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-factorial $a |- iff factorial a b exists x0 exists x1 and seqat x0 x1 0 S 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 = x4 * x3 S x2 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x5 a $.
 $d x5 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x0 x5 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x1 x5 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x2 x5 $.
 $d x3 x4 $.
 $d x3 x5 $.
 $d x4 x5 $.
 df-fibonacci $a |- iff fibonacci a b exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 S 0 S 0 and seqat x0 x1 a b forall x2 implies < S x2 a exists x3 exists x4 exists x5 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and seqat x0 x1 S S x2 x5 = x5 + x3 x4 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-binomial $a |- iff binomial a b c or exists x0 exists x1 exists x2 exists x3 and natdiff a b x0 and factorial a x1 and factorial b x2 and factorial x0 x3 = x1 * c * x2 x3 and < a b = c 0 $.
 $} df-arithterm $a |- iff arithterm a b c d = d + a * b c $.
 ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 df-geomterm $a |- iff geomterm a b c d exists x0 and pow b c x0 = d * a x0 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-arithsum $a |- iff arithsum a b c d exists x0 exists x1 and seqsum x0 x1 c d forall x2 implies < x2 c exists x3 and seqat x0 x1 x2 x3 arithterm a b x2 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x2 a $.
 $d x2 b $.
 $d x2 c $.
 $d x2 d $.
 $d x3 a $.
 $d x3 b $.
 $d x3 c $.
 $d x3 d $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x2 x3 $.
 df-geomseries $a |- iff geomseries a b c d exists x0 exists x1 and seqsum x0 x1 c d forall x2 implies < x2 c exists x3 and seqat x0 x1 x2 x3 geomterm a b x2 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-divisorcount $a |- iff divisorcount a b and positive a exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and implies divides S x2 a = x4 S x3 implies not divides S x2 a = x4 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-divisorsum $a |- iff divisorsum a b and positive a exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and implies divides S x2 a = x4 + x3 S x2 implies not divides S x2 a = x4 x3 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x1 a $.
 $d x1 b $.
 $d x2 a $.
 $d x2 b $.
 $d x3 a $.
 $d x3 b $.
 $d x4 a $.
 $d x4 b $.
 $d x0 x1 $.
 $d x0 x2 $.
 $d x0 x3 $.
 $d x0 x4 $.
 $d x1 x2 $.
 $d x1 x3 $.
 $d x1 x4 $.
 $d x2 x3 $.
 $d x2 x4 $.
 $d x3 x4 $.
 df-eulerphi $a |- iff eulerphi a b and positive a exists x0 exists x1 and seqat x0 x1 0 0 and seqat x0 x1 a b forall x2 implies < x2 a exists x3 exists x4 and seqat x0 x1 x2 x3 and seqat x0 x1 S x2 x4 and implies coprime S x2 a = x4 S x3 implies not coprime S x2 a = x4 x3 $.
 $} ${ $d x0 a $.
 df-perfectnumber $a |- iff perfectnumber a and positive a exists x0 and divisorsum a x0 = x0 + a a $.
 $} ${ $d x0 a $.
 df-abundantnumber $a |- iff abundantnumber a and positive a exists x0 and divisorsum a x0 < + a a x0 $.
 $} ${ $d x0 a $.
 df-deficientnumber $a |- iff deficientnumber a and positive a exists x0 and divisorsum a x0 < x0 + a a $.
 $} df-inteq $a |- iff inteq a b c d = + a d + c b $.
 df-intle $a |- iff intle a b c d le + a d + c b $.
 df-intlt $a |- iff intlt a b c d < + a d + c b $.
 df-intadd $a |- iff intadd a b c d e f inteq e f + a c + b d $.
 df-intmul $a |- iff intmul a b c d e f inteq e f + * a c * b d + * a d * b c $.
 df-intneg $a |- iff intneg a b c d inteq c d b a $.
 df-intabs $a |- iff intabs a b c or = a + b c = b + a c $.
 df-qvalid $a |- iff qvalid a b c positive c $.
 df-qeq $a |- iff qeq a b c d e f and positive c and positive f inteq * a f * b f * d c * e c $.
 df-qle $a |- iff qle a b c d e f and positive c and positive f intle * a f * b f * d c * e c $.
 df-qlt $a |- iff qlt a b c d e f and positive c and positive f intlt * a f * b f * d c * e c $.
 df-qadd $a |- iff qadd a b c d e f g h i and qvalid a b c and qvalid d e f and qvalid g h i qeq g h i + * a f * d c + * b f * e c * c f $.
 df-qmul $a |- iff qmul a b c d e f g h i and qvalid a b c and qvalid d e f and qvalid g h i qeq g h i + * a d * b e + * a e * b d * c f $.
 df-qneg $a |- iff qneg a b c d e f qeq d e f b a c $.
 df-qabs $a |- iff qabs a b c d e and positive e or and le b a qeq a b c d 0 e and le a b qeq b a c d 0 e $.
 df-ratbetween $a |- iff ratbetween a b c d e f and ratle c d a b ratle a b e f $.
 df-ratabsle $a |- iff ratabsle a b c d e f and positive b and positive d and positive f and le * f * a d + * f * c b * e * b d le * f * c b + * f * a d * e * b d $.
 df-ratabslt $a |- iff ratabslt a b c d e f and positive b and positive d and positive f and < * f * a d + * f * c b * e * b d < * f * c b + * f * a d * e * b d $.
 df-sqrtlower $a |- iff sqrtlower a b c and positive c < * b b * a * c c $.
 df-sqrtupper $a |- iff sqrtupper a b c and positive c < * a * c c * b b $.
 df-sqrtinterval $a |- iff sqrtinterval a b c d e and sqrtlower a b c sqrtupper a d e $.
 ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x0 x1 $.
 df-nthrootlower $a |- iff nthrootlower a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 < x0 * a x1 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x0 x1 $.
 df-nthrootupper $a |- iff nthrootupper a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 < * a x1 x0 $.
 $} ${ $d x0 a $.
 $d x0 b $.
 $d x0 c $.
 $d x0 d $.
 $d x1 a $.
 $d x1 b $.
 $d x1 c $.
 $d x1 d $.
 $d x0 x1 $.
 df-nthrootexact $a |- iff nthrootexact a b c d and positive b and positive d exists x0 exists x1 and pow c b x0 and pow d b x1 = x0 * a x1 $.
 $} $( Closed target formulas only; these are not logical assertions. $) $( There are arbitrarily large primes. $) euclid-primes-statement $a statement forall x0 exists x1 and < x0 x1 prime x1 $.
 $( Division with quotient and a smaller remainder. $) division-algorithm-statement $a statement forall x0 forall x1 implies positive x1 exists x2 exists x3 and = x0 + * x1 x2 x3 < x3 x1 $.
 $( Every pair of naturals has a greatest common divisor. $) gcd-existence-statement $a statement forall x0 forall x1 exists x2 gcdrel x0 x1 x2 $.
 $( Every pair of positive naturals has a least common multiple. $) lcm-existence-statement $a statement forall x0 forall x1 exists x2 lcmrel x0 x1 x2 $.
 $( The product of gcd and lcm equals the product of the inputs. $) gcd-lcm-product-statement $a statement forall x0 forall x1 forall x2 forall x3 implies and gcdrel x0 x1 x2 lcmrel x0 x1 x3 = * x2 x3 * x0 x1 $.
 $( Every natural above one has a prime divisor. $) prime-divisor-statement $a statement forall x0 implies < S 0 x0 exists x1 and prime x1 divides x1 x0 $.
 $( Coprime naturals admit a signed Bezout identity. $) bezout-coprime-statement $a statement forall x0 forall x1 implies coprime x0 x1 exists x2 exists x3 exists x4 exists x5 inteq + * x0 x2 * x1 x4 + * x0 x3 * x1 x5 S 0 0 $.
 $( Chinese remainder theorem for two coprime moduli. $) crt-two-moduli-statement $a statement forall x0 forall x1 forall x2 forall x3 implies and positive x2 and positive x3 coprime x2 x3 exists x4 and congruent x4 x0 x2 congruent x4 x1 x3 $.
 $( Fermat's little theorem in a^p congruent a form. $) fermat-little-statement $a statement forall x0 forall x1 implies prime x1 exists x2 and pow x0 x1 x2 congruent x2 x0 x1 $.
 $( Euler's theorem for coprime base and modulus. $) euler-theorem-statement $a statement forall x0 forall x1 forall x2 implies and positive x1 and coprime x0 x1 eulerphi x1 x2 exists x3 and pow x0 x2 x3 congruent x3 S 0 x1 $.
 $( Wilson's theorem: (p-1)! is congruent to -1 modulo p. $) wilson-statement $a statement forall x0 implies prime x0 exists x1 exists x2 and natdiff x0 S 0 x1 and factorial x1 x2 congruent x2 x1 x0 $.
 $( A prime congruent to one modulo four is a sum of two squares. $) fermat-two-squares-statement $a statement forall x0 implies and prime x0 congruent x0 S 0 S S S S 0 sumtwosquares x0 $.
 $( Every natural is a sum of four squares. $) lagrange-four-squares-statement $a statement forall x0 sumfoursquares x0 $.
 $( Every positive nonsquare parameter has a nontrivial Pell solution. $) pell-existence-statement $a statement forall x0 implies and positive x0 not square x0 exists x1 exists x2 and positive x2 pellsolution x0 x1 x2 $.
 $( Every natural has a squarefree-times-square decomposition. $) squarefree-divisor-statement $a statement forall x0 exists x1 exists x2 and squarefree x1 and square x2 = x0 * x1 x2 $.
 $( Multiplicative order divides Euler's totient. $) order-divides-phi-statement $a statement forall x0 forall x1 forall x2 forall x3 implies and multiplicativeorder x0 x1 x2 eulerphi x1 x3 divides x2 x3 $.
 $( The divisor count is odd exactly for squares. $) divisorcount-square-statement $a statement forall x0 forall x1 implies and positive x0 divisorcount x0 x1 iff even x1 not square x0 $.
 $( Every prime is deficient. $) prime-deficient-statement $a statement forall x0 implies prime x0 deficientnumber x0 $.
 $( The Euclid construction from a Mersenne prime yields an even perfect number. $) euclid-even-perfect-statement $a statement forall x0 forall x1 implies and prime x1 mersenne x1 x0 exists x2 exists x3 exists x4 and natdiff x0 S 0 x3 and pow S S 0 x3 x4 and = x2 * x4 x1 perfectnumber x2 $.
 $( Zero factorial equals one. $) factorial-zero-statement $a statement factorial 0 S 0 $.
 $( Factorial recurrence. $) factorial-step-statement $a statement forall x0 forall x1 forall x2 implies and factorial x0 x1 factorial S x0 x2 = x2 * S x0 x1 $.
 $( Fibonacci recurrence. $) fibonacci-step-statement $a statement forall x0 forall x1 forall x2 forall x3 implies and fibonacci x0 x1 and fibonacci S x0 x2 fibonacci S S x0 x3 = x3 + x1 x2 $.
 $( Binomial coefficient symmetry. $) binomial-symmetry-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 implies and natdiff x0 x1 x2 and binomial x0 x1 x3 binomial x0 x2 x4 = x3 x4 $.
 $( Pascal's binomial recurrence. $) pascal-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 implies and positive x1 and binomial x0 x1 x2 and binomial x0 x3 x4 natdiff x1 S 0 x3 exists x5 and binomial S x0 x1 x5 = x5 + x2 x4 $.
 $( Twice an arithmetic sum equals n times twice the start plus (n-1)d. $) arithmetic-series-statement $a statement forall x0 forall x1 forall x2 forall x3 implies and positive x2 arithsum x0 x1 x2 x3 exists x4 and natdiff x2 S 0 x4 = * S S 0 x3 * x2 + * S S 0 x0 * x1 x4 $.
 $( Cross-multiplied finite geometric series identity. $) geometric-series-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 implies and geomseries x0 x1 x2 x3 pow x1 x2 x4 = + * x3 x1 x0 + x3 * x0 x4 $.
 $( Triangle inequality for integer-pair absolute value. $) integer-triangle-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 forall x5 forall x6 implies and intabs x0 x1 x4 and intabs x2 x3 x5 intabs + x0 x2 + x1 x3 x6 le x6 + x4 x5 $.
 $( A signed rational lies strictly between any two distinct signed rationals. $) rational-density-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 forall x5 implies qlt x0 x1 x2 x3 x4 x5 exists x6 exists x7 exists x8 and qlt x0 x1 x2 x6 x7 x8 qlt x6 x7 x8 x3 x4 x5 $.
 $( Triangle inequality for signed rationals. $) rational-triangle-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 forall x5 forall x6 forall x7 forall x8 forall x9 forall x10 forall x11 forall x12 forall x13 forall x14 implies and qadd x0 x1 x2 x3 x4 x5 x6 x7 x8 and qabs x0 x1 x2 x9 x10 and qabs x3 x4 x5 x11 x12 qabs x6 x7 x8 x13 x14 ratle x13 x14 + * x9 x12 * x11 x10 * x10 x12 $.
 $( Archimedean bound in natural cross-multiplied form. $) archimedean-statement $a statement forall x0 forall x1 implies positive x1 exists x2 < x0 * x1 x2 $.
 $( Every positive square root is bracketed by rational endpoints of a fixed positive denominator. $) sqrt-rational-cell-statement $a statement forall x0 forall x1 implies and positive x0 positive x1 exists x2 exists x3 sqrtinterval x0 x2 x1 x3 x1 $.
 $( The square root of a prime has no reduced rational representation. $) sqrt-prime-irrational-statement $a statement forall x0 forall x1 forall x2 implies and prime x0 and positive x2 coprime x1 x2 not = * x1 x1 * x0 * x2 x2 $.
 $( A reduced rational whose positive power is a natural has denominator one. $) nthroot-rational-criterion-statement $a statement forall x0 forall x1 forall x2 forall x3 implies and nthrootexact x0 x1 x2 x3 coprime x2 x3 = x3 S 0 $.
 $( A strict square-root interval has its lower endpoint below its upper endpoint. $) sqrt-interval-order-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 implies sqrtinterval x0 x1 x2 x3 x4 ratlt x1 x2 x3 x4 $.
 $( An absolute-error certificate remains valid under a larger tolerance. $) absolute-error-monotone-statement $a statement forall x0 forall x1 forall x2 forall x3 forall x4 forall x5 forall x6 forall x7 implies and ratabsle x0 x1 x2 x3 x4 x5 ratle x4 x5 x6 x7 ratabsle x0 x1 x2 x3 x6 x7 $.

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

${
$v ug-v5-3 $.
rl-r2-890d62ee3c84_f0 $f var ug-v5-3 $.
$v ug-v5-4 $.
rl-r2-890d62ee3c84_f1 $f var ug-v5-4 $.
$v ug-v5-9 $.
rl-r2-890d62ee3c84_f2 $f var ug-v5-9 $.
$v ug-v6-1 $.
rl-r2-890d62ee3c84_f3 $f wff ug-v6-1 $.
$d ug-v5-3 ug-v5-4 $.
$d ug-v5-4 ug-v5-9 $.
rl-r2-890d62ee3c84_e0 $e |- = S ug-v5-3 S ug-v5-9 $.
rl-r2-890d62ee3c84 $p |- forall ug-v5-4 = ug-v5-3 ug-v5-9 $= rl-r2-890d62ee3c84_f1 rl-r2-890d62ee3c84_f0 tvar rl-r2-890d62ee3c84_f2 tvar binpred_equals wff_atom rl-r2-890d62ee3c84_f0 tvar tsucc rl-r2-890d62ee3c84_f2 tvar tsucc binpred_equals wff_atom rl-r2-890d62ee3c84_e0 rl-r2-890d62ee3c84_f0 rl-r2-890d62ee3c84_f2 pa_ax2 rl-d211-g18 $.
$}
