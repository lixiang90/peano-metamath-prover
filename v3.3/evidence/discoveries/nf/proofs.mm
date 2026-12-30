$c " "_k ( (+) (/) (x) ) +c , --> -. -/\ -1-1-> -1-1-onto-> -> -i^i -onto-> .c / /. /\ 0c 1c 1st 2c 2nd 3c : <-> <. << <[fin] <_[fin] <_c <c = =/= >. >> A. AddC Antisym C. C_ Can Clos1 Compose Connex Cross Cup Disj Dom E! E* E. Er Even[fin] Ext F. F/ F/_ FRec Fin Fix Fn Fns Fr FullFun Fun Funs Image Image_k Ins2 Ins2_k Ins3 Ins3_k Ins4 Isom NC Nc Nc[fin] Nn Odd[fin] Or P6 PProd Phi Po Proj1 Proj2 Pw1Fn Ran Ref SCan SI SI_3 SI_k Sp[ac] Sp[fin] Swap Sym T. T_c TcFn Trans U. U.1 U_ We X. X._k [ [. [_ \ \/ \/_ ] ]. ]_ ^c ^m ^pm _E _I _I_k _S _S[fin] _S_k _T[fin] _V ` `' `'_k cadd class dom e. e/ hadd i^i if iota o. o._k ran setvar u. wff { | |- |-> |^| |^|_ |` } ~ ~P ~P1 ~~ $.
${ $v ph $. v33h0.0 $f wff ph $. wn $a wff -. ph $. $}
${ $v ph ps $. v33h1.0 $f wff ph $. v33h1.1 $f wff ps $. wi $a wff ( ph -> ps ) $. $}
${ $v ph ps $. v33h2.0 $f wff ph $. v33h2.1 $f wff ps $. v33h2.2 $e |- ph $. v33h2.3 $e |- ( ph -> ps ) $. ax-mp $a |- ps $. $}
${ $v ph ps $. v33h3.0 $f wff ph $. v33h3.1 $f wff ps $. ax-1 $a |- ( ph -> ( ps -> ph ) ) $. $}
${ $v ph ps ch $. v33h4.0 $f wff ph $. v33h4.1 $f wff ps $. v33h4.2 $f wff ch $. ax-2 $a |- ( ( ph -> ( ps -> ch ) ) -> ( ( ph -> ps ) -> ( ph -> ch ) ) ) $. $}
${ $v ph ps $. v33h5.0 $f wff ph $. v33h5.1 $f wff ps $. ax-3 $a |- ( ( -. ph -> -. ps ) -> ( ps -> ph ) ) $. $}
${ $v ph ps $. v33h6.0 $f wff ph $. v33h6.1 $f wff ps $. wb $a wff ( ph <-> ps ) $. $}
${ $v ph ps $. v33h7.0 $f wff ph $. v33h7.1 $f wff ps $. df-bi $a |- -. ( ( ( ph <-> ps ) -> -. ( ( ph -> ps ) -> -. ( ps -> ph ) ) ) -> -. ( -. ( ( ph -> ps ) -> -. ( ps -> ph ) ) -> ( ph <-> ps ) ) ) $. $}
${ $v ph ps $. v33h8.0 $f wff ph $. v33h8.1 $f wff ps $. wo $a wff ( ph \/ ps ) $. $}
${ $v ph ps $. v33h9.0 $f wff ph $. v33h9.1 $f wff ps $. wa $a wff ( ph /\ ps ) $. $}
${ $v ph ps $. v33h10.0 $f wff ph $. v33h10.1 $f wff ps $. df-or $a |- ( ( ph \/ ps ) <-> ( -. ph -> ps ) ) $. $}
${ $v ph ps $. v33h11.0 $f wff ph $. v33h11.1 $f wff ps $. df-an $a |- ( ( ph /\ ps ) <-> -. ( ph -> -. ps ) ) $. $}
${ $v ph ps ch $. v33h12.0 $f wff ph $. v33h12.1 $f wff ps $. v33h12.2 $f wff ch $. w3o $a wff ( ph \/ ps \/ ch ) $. $}
${ $v ph ps ch $. v33h13.0 $f wff ph $. v33h13.1 $f wff ps $. v33h13.2 $f wff ch $. w3a $a wff ( ph /\ ps /\ ch ) $. $}
${ $v ph ps ch $. v33h14.0 $f wff ph $. v33h14.1 $f wff ps $. v33h14.2 $f wff ch $. df-3or $a |- ( ( ph \/ ps \/ ch ) <-> ( ( ph \/ ps ) \/ ch ) ) $. $}
${ $v ph ps ch $. v33h15.0 $f wff ph $. v33h15.1 $f wff ps $. v33h15.2 $f wff ch $. df-3an $a |- ( ( ph /\ ps /\ ch ) <-> ( ( ph /\ ps ) /\ ch ) ) $. $}
${ $v ph ps $. v33h16.0 $f wff ph $. v33h16.1 $f wff ps $. wnan $a wff ( ph -/\ ps ) $. $}
${ $v ph ps $. v33h17.0 $f wff ph $. v33h17.1 $f wff ps $. df-nan $a |- ( ( ph -/\ ps ) <-> -. ( ph /\ ps ) ) $. $}
${ $v ph ps $. v33h18.0 $f wff ph $. v33h18.1 $f wff ps $. wxo $a wff ( ph \/_ ps ) $. $}
${ $v ph ps $. v33h19.0 $f wff ph $. v33h19.1 $f wff ps $. df-xor $a |- ( ( ph \/_ ps ) <-> -. ( ph <-> ps ) ) $. $}
${ wtru $a wff T. $. $}
${ wfal $a wff F. $. $}
${ $v ph $. v33h22.0 $f wff ph $. df-tru $a |- ( T. <-> ( ph <-> ph ) ) $. $}
${ df-fal $a |- ( F. <-> -. T. ) $. $}
${ $v ph ps ch $. v33h24.0 $f wff ph $. v33h24.1 $f wff ps $. v33h24.2 $f wff ch $. whad $a wff hadd ( ph , ps , ch ) $. $}
${ $v ph ps ch $. v33h25.0 $f wff ph $. v33h25.1 $f wff ps $. v33h25.2 $f wff ch $. wcad $a wff cadd ( ph , ps , ch ) $. $}
${ $v ph ps ch $. v33h26.0 $f wff ph $. v33h26.1 $f wff ps $. v33h26.2 $f wff ch $. df-had $a |- ( hadd ( ph , ps , ch ) <-> ( ( ph \/_ ps ) \/_ ch ) ) $. $}
${ $v ph ps ch $. v33h27.0 $f wff ph $. v33h27.1 $f wff ps $. v33h27.2 $f wff ch $. df-cad $a |- ( cadd ( ph , ps , ch ) <-> ( ( ph /\ ps ) \/ ( ch /\ ( ph \/_ ps ) ) ) ) $. $}
${ $v ph ps ch th ta $. v33h28.0 $f wff ph $. v33h28.1 $f wff ps $. v33h28.2 $f wff ch $. v33h28.3 $f wff th $. v33h28.4 $f wff ta $. ax-meredith $a |- ( ( ( ( ( ph -> ps ) -> ( -. ch -> -. th ) ) -> ch ) -> ta ) -> ( ( ta -> ph ) -> ( th -> ph ) ) ) $. $}
${ $v ph x $. v33h29.0 $f wff ph $. v33h29.1 $f setvar x $. wal $a wff A. x ph $. $}
${ $v ph x $. v33h30.0 $f wff ph $. v33h30.1 $f setvar x $. wex $a wff E. x ph $. $}
${ $v ph x $. v33h31.0 $f wff ph $. v33h31.1 $f setvar x $. df-ex $a |- ( E. x ph <-> -. A. x -. ph ) $. $}
${ $v ph x $. v33h32.0 $f wff ph $. v33h32.1 $f setvar x $. wnf $a wff F/ x ph $. $}
${ $v ph x $. v33h33.0 $f wff ph $. v33h33.1 $f setvar x $. df-nf $a |- ( F/ x ph <-> A. x ( ph -> A. x ph ) ) $. $}
${ $v ph x $. v33h34.0 $f wff ph $. v33h34.1 $f setvar x $. v33h34.2 $e |- ph $. ax-gen $a |- A. x ph $. $}
${ $v ph ps x $. v33h35.0 $f wff ph $. v33h35.1 $f wff ps $. v33h35.2 $f setvar x $. ax-5 $a |- ( A. x ( ph -> ps ) -> ( A. x ph -> A. x ps ) ) $. $}
${ $v ph x $. v33h36.0 $f wff ph $. v33h36.1 $f setvar x $. $d ph x $. ax-17 $a |- ( ph -> A. x ph ) $. $}
${ $v x $. v33h37.0 $f setvar x $. cv $a class x $. $}
${ $v A B $. v33h38.0 $f class A $. v33h38.1 $f class B $. wceq $a wff A = B $. $}
${ $v ph x y $. v33h39.0 $f wff ph $. v33h39.1 $f setvar x $. v33h39.2 $f setvar y $. wsb $a wff [ y / x ] ph $. $}
${ $v ph x y $. v33h40.0 $f wff ph $. v33h40.1 $f setvar x $. v33h40.2 $f setvar y $. df-sb $a |- ( [ y / x ] ph <-> ( ( x = y -> ph ) /\ E. x ( x = y /\ ph ) ) ) $. $}
${ $v x y $. v33h41.0 $f setvar x $. v33h41.1 $f setvar y $. ax-9 $a |- -. A. x -. x = y $. $}
${ $v x y z $. v33h42.0 $f setvar x $. v33h42.1 $f setvar y $. v33h42.2 $f setvar z $. ax-8 $a |- ( x = y -> ( x = z -> y = z ) ) $. $}
${ $v A B $. v33h43.0 $f class A $. v33h43.1 $f class B $. wcel $a wff A e. B $. $}
${ $v x y z $. v33h44.0 $f setvar x $. v33h44.1 $f setvar y $. v33h44.2 $f setvar z $. ax-13 $a |- ( x = y -> ( x e. z -> y e. z ) ) $. $}
${ $v x y z $. v33h45.0 $f setvar x $. v33h45.1 $f setvar y $. v33h45.2 $f setvar z $. ax-14 $a |- ( x = y -> ( z e. x -> z e. y ) ) $. $}
${ $v ph x $. v33h46.0 $f wff ph $. v33h46.1 $f setvar x $. ax-6 $a |- ( -. A. x ph -> A. x -. A. x ph ) $. $}
${ $v ph x y $. v33h47.0 $f wff ph $. v33h47.1 $f setvar x $. v33h47.2 $f setvar y $. ax-7 $a |- ( A. x A. y ph -> A. y A. x ph ) $. $}
${ $v ph x y $. v33h48.0 $f wff ph $. v33h48.1 $f setvar x $. v33h48.2 $f setvar y $. ax-11 $a |- ( x = y -> ( A. y ph -> A. x ( x = y -> ph ) ) ) $. $}
${ $v x y z $. v33h49.0 $f setvar x $. v33h49.1 $f setvar y $. v33h49.2 $f setvar z $. ax-12 $a |- ( -. x = y -> ( y = z -> A. x y = z ) ) $. $}
${ $v ph x $. v33h50.0 $f wff ph $. v33h50.1 $f setvar x $. ax-4 $a |- ( A. x ph -> ph ) $. $}
${ $v ph ps x $. v33h51.0 $f wff ph $. v33h51.1 $f wff ps $. v33h51.2 $f setvar x $. ax-5o $a |- ( A. x ( A. x ph -> ps ) -> ( A. x ph -> A. x ps ) ) $. $}
${ $v ph x $. v33h52.0 $f wff ph $. v33h52.1 $f setvar x $. ax-6o $a |- ( -. A. x -. A. x ph -> ph ) $. $}
${ $v ph x y $. v33h53.0 $f wff ph $. v33h53.1 $f setvar x $. v33h53.2 $f setvar y $. ax-9o $a |- ( A. x ( x = y -> A. x ph ) -> ph ) $. $}
${ $v ph x y $. v33h54.0 $f wff ph $. v33h54.1 $f setvar x $. v33h54.2 $f setvar y $. ax-10o $a |- ( A. x x = y -> ( A. x ph -> A. y ph ) ) $. $}
${ $v x y $. v33h55.0 $f setvar x $. v33h55.1 $f setvar y $. ax-10 $a |- ( A. x x = y -> A. y y = x ) $. $}
${ $v ph x y $. v33h56.0 $f wff ph $. v33h56.1 $f setvar x $. v33h56.2 $f setvar y $. ax-11o $a |- ( -. A. x x = y -> ( x = y -> ( ph -> A. x ( x = y -> ph ) ) ) ) $. $}
${ $v x y z $. v33h57.0 $f setvar x $. v33h57.1 $f setvar y $. v33h57.2 $f setvar z $. ax-12o $a |- ( -. A. z z = x -> ( -. A. z z = y -> ( x = y -> A. z x = y ) ) ) $. $}
${ $v x y z $. v33h58.0 $f setvar x $. v33h58.1 $f setvar y $. v33h58.2 $f setvar z $. ax-15 $a |- ( -. A. z z = x -> ( -. A. z z = y -> ( x e. y -> A. z x e. y ) ) ) $. $}
${ $v ph x y $. v33h59.0 $f wff ph $. v33h59.1 $f setvar x $. v33h59.2 $f setvar y $. $d x y $. ax-16 $a |- ( A. x x = y -> ( ph -> A. x ph ) ) $. $}
${ $v ph x $. v33h60.0 $f wff ph $. v33h60.1 $f setvar x $. weu $a wff E! x ph $. $}
${ $v ph x $. v33h61.0 $f wff ph $. v33h61.1 $f setvar x $. wmo $a wff E* x ph $. $}
${ $v ph x y $. v33h62.0 $f wff ph $. v33h62.1 $f setvar x $. v33h62.2 $f setvar y $. $d ph y $. $d x y $. df-eu $a |- ( E! x ph <-> E. y A. x ( ph <-> x = y ) ) $. $}
${ $v ph x $. v33h63.0 $f wff ph $. v33h63.1 $f setvar x $. df-mo $a |- ( E* x ph <-> ( E. x ph -> E! x ph ) ) $. $}
${ $v ph x y $. v33h64.0 $f wff ph $. v33h64.1 $f setvar x $. v33h64.2 $f setvar y $. $d x y $. ax-7d $a |- ( A. x A. y ph -> A. y A. x ph ) $. $}
${ $v x y z $. v33h65.0 $f setvar x $. v33h65.1 $f setvar y $. v33h65.2 $f setvar z $. $d x y $. $d x z $. $d y z $. ax-8d $a |- ( x = y -> ( x = z -> y = z ) ) $. $}
${ $v x $. v33h66.0 $f setvar x $. ax-9d1 $a |- -. A. x -. x = x $. $}
${ $v x y $. v33h67.0 $f setvar x $. v33h67.1 $f setvar y $. $d x y $. ax-9d2 $a |- -. A. x -. x = y $. $}
${ $v x y $. v33h68.0 $f setvar x $. v33h68.1 $f setvar y $. $d x y $. ax-10d $a |- ( A. x x = y -> A. y y = x ) $. $}
${ $v ph x y $. v33h69.0 $f wff ph $. v33h69.1 $f setvar x $. v33h69.2 $f setvar y $. $d x y $. ax-11d $a |- ( x = y -> ( A. y ph -> A. x ( x = y -> ph ) ) ) $. $}
${ $v x y z $. v33h70.0 $f setvar x $. v33h70.1 $f setvar y $. v33h70.2 $f setvar z $. $d x y $. $d x z $. $d y z $. ax-ext $a |- ( A. z ( z e. x <-> z e. y ) -> x = y ) $. $}
${ $v ph x $. v33h71.0 $f wff ph $. v33h71.1 $f setvar x $. cab $a class { x | ph } $. $}
${ $v ph x y $. v33h72.0 $f wff ph $. v33h72.1 $f setvar x $. v33h72.2 $f setvar y $. df-clab $a |- ( x e. { y | ph } <-> [ x / y ] ph ) $. $}
${ $v x y z A B $. v33h73.0 $f setvar x $. v33h73.1 $f setvar y $. v33h73.2 $f setvar z $. v33h73.3 $f class A $. v33h73.4 $f class B $. v33h73.5 $e |- ( A. x ( x e. y <-> x e. z ) -> y = z ) $. $d A x $. $d B x $. $d x y $. $d x z $. $d y z $. df-cleq $a |- ( A = B <-> A. x ( x e. A <-> x e. B ) ) $. $}
${ $v x A B $. v33h74.0 $f setvar x $. v33h74.1 $f class A $. v33h74.2 $f class B $. $d A x $. $d B x $. df-clel $a |- ( A e. B <-> E. x ( x = A /\ x e. B ) ) $. $}
${ $v x A $. v33h75.0 $f setvar x $. v33h75.1 $f class A $. wnfc $a wff F/_ x A $. $}
${ $v x y A $. v33h76.0 $f setvar x $. v33h76.1 $f setvar y $. v33h76.2 $f class A $. $d A y $. $d x y $. df-nfc $a |- ( F/_ x A <-> A. y F/ x y e. A ) $. $}
${ $v A B $. v33h77.0 $f class A $. v33h77.1 $f class B $. wne $a wff A =/= B $. $}
${ $v A B $. v33h78.0 $f class A $. v33h78.1 $f class B $. wnel $a wff A e/ B $. $}
${ $v A B $. v33h79.0 $f class A $. v33h79.1 $f class B $. df-ne $a |- ( A =/= B <-> -. A = B ) $. $}
${ $v A B $. v33h80.0 $f class A $. v33h80.1 $f class B $. df-nel $a |- ( A e/ B <-> -. A e. B ) $. $}
${ $v ph x A $. v33h81.0 $f wff ph $. v33h81.1 $f setvar x $. v33h81.2 $f class A $. wral $a wff A. x e. A ph $. $}
${ $v ph x A $. v33h82.0 $f wff ph $. v33h82.1 $f setvar x $. v33h82.2 $f class A $. wrex $a wff E. x e. A ph $. $}
${ $v ph x A $. v33h83.0 $f wff ph $. v33h83.1 $f setvar x $. v33h83.2 $f class A $. wreu $a wff E! x e. A ph $. $}
${ $v ph x A $. v33h84.0 $f wff ph $. v33h84.1 $f setvar x $. v33h84.2 $f class A $. wrmo $a wff E* x e. A ph $. $}
${ $v ph x A $. v33h85.0 $f wff ph $. v33h85.1 $f setvar x $. v33h85.2 $f class A $. crab $a class { x e. A | ph } $. $}
${ $v ph x A $. v33h86.0 $f wff ph $. v33h86.1 $f setvar x $. v33h86.2 $f class A $. df-ral $a |- ( A. x e. A ph <-> A. x ( x e. A -> ph ) ) $. $}
${ $v ph x A $. v33h87.0 $f wff ph $. v33h87.1 $f setvar x $. v33h87.2 $f class A $. df-rex $a |- ( E. x e. A ph <-> E. x ( x e. A /\ ph ) ) $. $}
${ $v ph x A $. v33h88.0 $f wff ph $. v33h88.1 $f setvar x $. v33h88.2 $f class A $. df-reu $a |- ( E! x e. A ph <-> E! x ( x e. A /\ ph ) ) $. $}
${ $v ph x A $. v33h89.0 $f wff ph $. v33h89.1 $f setvar x $. v33h89.2 $f class A $. df-rmo $a |- ( E* x e. A ph <-> E* x ( x e. A /\ ph ) ) $. $}
${ $v ph x A $. v33h90.0 $f wff ph $. v33h90.1 $f setvar x $. v33h90.2 $f class A $. df-rab $a |- { x e. A | ph } = { x | ( x e. A /\ ph ) } $. $}
${ cvv $a class _V $. $}
${ $v x $. v33h92.0 $f setvar x $. df-v $a |- _V = { x | x = x } $. $}
${ $v ph x A $. v33h93.0 $f wff ph $. v33h93.1 $f setvar x $. v33h93.2 $f class A $. wsbc $a wff [. A / x ]. ph $. $}
${ $v ph x A $. v33h94.0 $f wff ph $. v33h94.1 $f setvar x $. v33h94.2 $f class A $. df-sbc $a |- ( [. A / x ]. ph <-> A e. { x | ph } ) $. $}
${ $v x A B $. v33h95.0 $f setvar x $. v33h95.1 $f class A $. v33h95.2 $f class B $. csb $a class [_ A / x ]_ B $. $}
${ $v x y A B $. v33h96.0 $f setvar x $. v33h96.1 $f setvar y $. v33h96.2 $f class A $. v33h96.3 $f class B $. $d A y $. $d B y $. $d x y $. df-csb $a |- [_ A / x ]_ B = { y | [. A / x ]. y e. B } $. $}
${ $v A B $. v33h97.0 $f class A $. v33h97.1 $f class B $. cnin $a class ( A -i^i B ) $. $}
${ $v A $. v33h98.0 $f class A $. ccompl $a class ~ A $. $}
${ $v A B $. v33h99.0 $f class A $. v33h99.1 $f class B $. cdif $a class ( A \ B ) $. $}
${ $v A B $. v33h100.0 $f class A $. v33h100.1 $f class B $. cun $a class ( A u. B ) $. $}
${ $v A B $. v33h101.0 $f class A $. v33h101.1 $f class B $. cin $a class ( A i^i B ) $. $}
${ $v A B $. v33h102.0 $f class A $. v33h102.1 $f class B $. csymdif $a class ( A (+) B ) $. $}
${ $v x A B $. v33h103.0 $f setvar x $. v33h103.1 $f class A $. v33h103.2 $f class B $. $d A x $. $d B x $. df-nin $a |- ( A -i^i B ) = { x | ( x e. A -/\ x e. B ) } $. $}
${ $v A $. v33h104.0 $f class A $. df-compl $a |- ~ A = ( A -i^i A ) $. $}
${ $v A B $. v33h105.0 $f class A $. v33h105.1 $f class B $. df-in $a |- ( A i^i B ) = ~ ( A -i^i B ) $. $}
${ $v A B $. v33h106.0 $f class A $. v33h106.1 $f class B $. df-un $a |- ( A u. B ) = ( ~ A -i^i ~ B ) $. $}
${ $v A B $. v33h107.0 $f class A $. v33h107.1 $f class B $. df-dif $a |- ( A \ B ) = ( A i^i ~ B ) $. $}
${ $v A B $. v33h108.0 $f class A $. v33h108.1 $f class B $. df-symdif $a |- ( A (+) B ) = ( ( A \ B ) u. ( B \ A ) ) $. $}
${ $v A B $. v33h109.0 $f class A $. v33h109.1 $f class B $. wss $a wff A C_ B $. $}
${ $v A B $. v33h110.0 $f class A $. v33h110.1 $f class B $. wpss $a wff A C. B $. $}
${ $v A B $. v33h111.0 $f class A $. v33h111.1 $f class B $. df-ss $a |- ( A C_ B <-> ( A i^i B ) = A ) $. $}
${ $v A B $. v33h112.0 $f class A $. v33h112.1 $f class B $. df-pss $a |- ( A C. B <-> ( A C_ B /\ A =/= B ) ) $. $}
${ c0 $a class (/) $. $}
${ df-nul $a |- (/) = ( _V \ _V ) $. $}
${ $v ph A B $. v33h115.0 $f wff ph $. v33h115.1 $f class A $. v33h115.2 $f class B $. cif $a class if ( ph , A , B ) $. $}
${ $v ph x A B $. v33h116.0 $f wff ph $. v33h116.1 $f setvar x $. v33h116.2 $f class A $. v33h116.3 $f class B $. $d A x $. $d B x $. $d ph x $. df-if $a |- if ( ph , A , B ) = { x | ( ( x e. A /\ ph ) \/ ( x e. B /\ -. ph ) ) } $. $}
${ $v A $. v33h117.0 $f class A $. cpw $a class ~P A $. $}
${ $v x A $. v33h118.0 $f setvar x $. v33h118.1 $f class A $. $d A x $. df-pw $a |- ~P A = { x | x C_ A } $. $}
${ $v A $. v33h119.0 $f class A $. csn $a class { A } $. $}
${ $v A B $. v33h120.0 $f class A $. v33h120.1 $f class B $. cpr $a class { A , B } $. $}
${ $v A B C $. v33h121.0 $f class A $. v33h121.1 $f class B $. v33h121.2 $f class C $. ctp $a class { A , B , C } $. $}
${ $v x A $. v33h122.0 $f setvar x $. v33h122.1 $f class A $. $d A x $. df-sn $a |- { A } = { x | x = A } $. $}
${ $v A B $. v33h123.0 $f class A $. v33h123.1 $f class B $. df-pr $a |- { A , B } = ( { A } u. { B } ) $. $}
${ $v A B C $. v33h124.0 $f class A $. v33h124.1 $f class B $. v33h124.2 $f class C $. df-tp $a |- { A , B , C } = ( { A , B } u. { C } ) $. $}
${ $v A $. v33h125.0 $f class A $. cuni $a class U. A $. $}
${ $v x y A $. v33h126.0 $f setvar x $. v33h126.1 $f setvar y $. v33h126.2 $f class A $. $d A x $. $d A y $. $d x y $. df-uni $a |- U. A = { x | E. y ( x e. y /\ y e. A ) } $. $}
${ $v A $. v33h127.0 $f class A $. cint $a class |^| A $. $}
${ $v x y A $. v33h128.0 $f setvar x $. v33h128.1 $f setvar y $. v33h128.2 $f class A $. $d A x $. $d A y $. $d x y $. df-int $a |- |^| A = { x | A. y ( y e. A -> x e. y ) } $. $}
${ $v x A B $. v33h129.0 $f setvar x $. v33h129.1 $f class A $. v33h129.2 $f class B $. ciun $a class U_ x e. A B $. $}
${ $v x A B $. v33h130.0 $f setvar x $. v33h130.1 $f class A $. v33h130.2 $f class B $. ciin $a class |^|_ x e. A B $. $}
${ $v x y A B $. v33h131.0 $f setvar x $. v33h131.1 $f setvar y $. v33h131.2 $f class A $. v33h131.3 $f class B $. $d A y $. $d B y $. $d x y $. df-iun $a |- U_ x e. A B = { y | E. x e. A y e. B } $. $}
${ $v x y A B $. v33h132.0 $f setvar x $. v33h132.1 $f setvar y $. v33h132.2 $f class A $. v33h132.3 $f class B $. $d A y $. $d B y $. $d x y $. df-iin $a |- |^|_ x e. A B = { y | A. x e. A y e. B } $. $}
${ $v A B $. v33h133.0 $f class A $. v33h133.1 $f class B $. copk $a class << A , B >> $. $}
${ $v A B $. v33h134.0 $f class A $. v33h134.1 $f class B $. df-opk $a |- << A , B >> = { { A } , { A , B } } $. $}
${ $v x y z w $. v33h135.0 $f setvar x $. v33h135.1 $f setvar y $. v33h135.2 $f setvar z $. v33h135.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-nin $a |- E. z A. w ( w e. z <-> ( w e. x -/\ w e. y ) ) $. $}
${ $v x y z w t $. v33h136.0 $f setvar x $. v33h136.1 $f setvar y $. v33h136.2 $f setvar z $. v33h136.3 $f setvar w $. v33h136.4 $f setvar t $. $d t w $. $d t x $. $d t y $. $d t z $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-xp $a |- E. y A. z ( z e. y <-> E. w E. t ( z = << w , t >> /\ t e. x ) ) $. $}
${ $v x y z w $. v33h137.0 $f setvar x $. v33h137.1 $f setvar y $. v33h137.2 $f setvar z $. v33h137.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-cnv $a |- E. y A. z A. w ( << z , w >> e. y <-> << w , z >> e. x ) $. $}
${ $v x y z w $. v33h138.0 $f setvar x $. v33h138.1 $f setvar y $. v33h138.2 $f setvar z $. v33h138.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-1c $a |- E. x A. y ( y e. x <-> E. z A. w ( w e. y <-> w = z ) ) $. $}
${ $v x y z w $. v33h139.0 $f setvar x $. v33h139.1 $f setvar y $. v33h139.2 $f setvar z $. v33h139.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-sset $a |- E. x A. y A. z ( << y , z >> e. x <-> A. w ( w e. y -> w e. z ) ) $. $}
${ $v x y z w $. v33h140.0 $f setvar x $. v33h140.1 $f setvar y $. v33h140.2 $f setvar z $. v33h140.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-si $a |- E. y A. z A. w ( << { z } , { w } >> e. y <-> << z , w >> e. x ) $. $}
${ $v x y z w t $. v33h141.0 $f setvar x $. v33h141.1 $f setvar y $. v33h141.2 $f setvar z $. v33h141.3 $f setvar w $. v33h141.4 $f setvar t $. $d t w $. $d t x $. $d t y $. $d t z $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-ins2 $a |- E. y A. z A. w A. t ( << { { z } } , << w , t >> >> e. y <-> << z , t >> e. x ) $. $}
${ $v x y z w t $. v33h142.0 $f setvar x $. v33h142.1 $f setvar y $. v33h142.2 $f setvar z $. v33h142.3 $f setvar w $. v33h142.4 $f setvar t $. $d t w $. $d t x $. $d t y $. $d t z $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-ins3 $a |- E. y A. z A. w A. t ( << { { z } } , << w , t >> >> e. y <-> << z , w >> e. x ) $. $}
${ $v x y z w $. v33h143.0 $f setvar x $. v33h143.1 $f setvar y $. v33h143.2 $f setvar z $. v33h143.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. ax-typlower $a |- E. y A. z ( z e. y <-> A. w << w , { z } >> e. x ) $. $}
${ $v x y z $. v33h144.0 $f setvar x $. v33h144.1 $f setvar y $. v33h144.2 $f setvar z $. $d x y $. $d x z $. $d y z $. ax-sn $a |- E. y A. z ( z e. y <-> z = x ) $. $}
${ $v A $. v33h145.0 $f class A $. cuni1 $a class U.1 A $. $}
${ c1c $a class 1c $. $}
${ $v A $. v33h147.0 $f class A $. cpw1 $a class ~P1 A $. $}
${ $v x y $. v33h148.0 $f setvar x $. v33h148.1 $f setvar y $. $d x y $. df-1c $a |- 1c = { x | E. y x = { y } } $. $}
${ $v A $. v33h149.0 $f class A $. df-pw1 $a |- ~P1 A = ( ~P A i^i 1c ) $. $}
${ $v A $. v33h150.0 $f class A $. df-uni1 $a |- U.1 A = U. ( A i^i 1c ) $. $}
${ $v A B $. v33h151.0 $f class A $. v33h151.1 $f class B $. cxpk $a class ( A X._k B ) $. $}
${ $v A $. v33h152.0 $f class A $. ccnvk $a class `'_k A $. $}
${ $v A $. v33h153.0 $f class A $. cins2k $a class Ins2_k A $. $}
${ $v A $. v33h154.0 $f class A $. cins3k $a class Ins3_k A $. $}
${ $v A $. v33h155.0 $f class A $. cp6 $a class P6 A $. $}
${ $v A B $. v33h156.0 $f class A $. v33h156.1 $f class B $. cimak $a class ( A "_k B ) $. $}
${ $v A B $. v33h157.0 $f class A $. v33h157.1 $f class B $. ccomk $a class ( A o._k B ) $. $}
${ $v A $. v33h158.0 $f class A $. csik $a class SI_k A $. $}
${ $v A $. v33h159.0 $f class A $. cimagek $a class Image_k A $. $}
${ cssetk $a class _S_k $. $}
${ cidk $a class _I_k $. $}
${ $v x y z A B $. v33h162.0 $f setvar x $. v33h162.1 $f setvar y $. v33h162.2 $f setvar z $. v33h162.3 $f class A $. v33h162.4 $f class B $. $d A x $. $d A y $. $d A z $. $d B x $. $d B y $. $d B z $. $d x y $. $d x z $. $d y z $. df-xpk $a |- ( A X._k B ) = { x | E. y E. z ( x = << y , z >> /\ ( y e. A /\ z e. B ) ) } $. $}
${ $v x y z A $. v33h163.0 $f setvar x $. v33h163.1 $f setvar y $. v33h163.2 $f setvar z $. v33h163.3 $f class A $. $d A x $. $d A y $. $d A z $. $d x y $. $d x z $. $d y z $. df-cnvk $a |- `'_k A = { x | E. y E. z ( x = << y , z >> /\ << z , y >> e. A ) } $. $}
${ $v x y z v u t A $. v33h164.0 $f setvar x $. v33h164.1 $f setvar y $. v33h164.2 $f setvar z $. v33h164.3 $f setvar v $. v33h164.4 $f setvar u $. v33h164.5 $f setvar t $. v33h164.6 $f class A $. $d A t $. $d A u $. $d A v $. $d A x $. $d A y $. $d A z $. $d t u $. $d t v $. $d t x $. $d t y $. $d t z $. $d u v $. $d u x $. $d u y $. $d u z $. $d v x $. $d v y $. $d v z $. $d x y $. $d x z $. $d y z $. df-ins2k $a |- Ins2_k A = { x | E. y E. z ( x = << y , z >> /\ E. t E. u E. v ( y = { { t } } /\ z = << u , v >> /\ << t , v >> e. A ) ) } $. $}
${ $v x y z v u t A $. v33h165.0 $f setvar x $. v33h165.1 $f setvar y $. v33h165.2 $f setvar z $. v33h165.3 $f setvar v $. v33h165.4 $f setvar u $. v33h165.5 $f setvar t $. v33h165.6 $f class A $. $d A t $. $d A u $. $d A v $. $d A x $. $d A y $. $d A z $. $d t u $. $d t v $. $d t x $. $d t y $. $d t z $. $d u v $. $d u x $. $d u y $. $d u z $. $d v x $. $d v y $. $d v z $. $d x y $. $d x z $. $d y z $. df-ins3k $a |- Ins3_k A = { x | E. y E. z ( x = << y , z >> /\ E. t E. u E. v ( y = { { t } } /\ z = << u , v >> /\ << t , u >> e. A ) ) } $. $}
${ $v x y A B $. v33h166.0 $f setvar x $. v33h166.1 $f setvar y $. v33h166.2 $f class A $. v33h166.3 $f class B $. $d A x $. $d A y $. $d B x $. $d B y $. $d x y $. df-imak $a |- ( A "_k B ) = { x | E. y e. B << y , x >> e. A } $. $}
${ $v A B $. v33h167.0 $f class A $. v33h167.1 $f class B $. df-cok $a |- ( A o._k B ) = ( ( Ins2_k A i^i Ins3_k `'_k B ) "_k _V ) $. $}
${ $v x A $. v33h168.0 $f setvar x $. v33h168.1 $f class A $. $d A x $. df-p6 $a |- P6 A = { x | ( _V X._k { { x } } ) C_ A } $. $}
${ $v x y z u t A $. v33h169.0 $f setvar x $. v33h169.1 $f setvar y $. v33h169.2 $f setvar z $. v33h169.3 $f setvar u $. v33h169.4 $f setvar t $. v33h169.5 $f class A $. $d A t $. $d A u $. $d A x $. $d A y $. $d A z $. $d t u $. $d t x $. $d t y $. $d t z $. $d u x $. $d u y $. $d u z $. $d x y $. $d x z $. $d y z $. df-sik $a |- SI_k A = { x | E. y E. z ( x = << y , z >> /\ E. t E. u ( y = { t } /\ z = { u } /\ << t , u >> e. A ) ) } $. $}
${ $v x y z $. v33h170.0 $f setvar x $. v33h170.1 $f setvar y $. v33h170.2 $f setvar z $. $d x y $. $d x z $. $d y z $. df-ssetk $a |- _S_k = { x | E. y E. z ( x = << y , z >> /\ y C_ z ) } $. $}
${ $v A $. v33h171.0 $f class A $. df-imagek $a |- Image_k A = ( ( _V X._k _V ) \ ( ( Ins2_k _S_k (+) Ins3_k ( _S_k o._k `'_k SI_k A ) ) "_k ~P1 ~P1 1c ) ) $. $}
${ $v x y z $. v33h172.0 $f setvar x $. v33h172.1 $f setvar y $. v33h172.2 $f setvar z $. $d x y $. $d x z $. $d y z $. df-idk $a |- _I_k = { x | E. y E. z ( x = << y , z >> /\ y = z ) } $. $}
${ $v ph x $. v33h173.0 $f wff ph $. v33h173.1 $f setvar x $. cio $a class ( iota x ph ) $. $}
${ $v ph x y $. v33h174.0 $f wff ph $. v33h174.1 $f setvar x $. v33h174.2 $f setvar y $. $d ph y $. $d x y $. df-iota $a |- ( iota x ph ) = U. { y | { x | ph } = { y } } $. $}
${ cnnc $a class Nn $. $}
${ c0c $a class 0c $. $}
${ $v A B $. v33h177.0 $f class A $. v33h177.1 $f class B $. cplc $a class ( A +c B ) $. $}
${ cfin $a class Fin $. $}
${ df-0c $a |- 0c = { (/) } $. $}
${ $v x y z A B $. v33h180.0 $f setvar x $. v33h180.1 $f setvar y $. v33h180.2 $f setvar z $. v33h180.3 $f class A $. v33h180.4 $f class B $. $d A x $. $d A y $. $d A z $. $d B x $. $d B y $. $d B z $. $d x y $. $d x z $. $d y z $. df-addc $a |- ( A +c B ) = { x | E. y e. A E. z e. B ( ( y i^i z ) = (/) /\ x = ( y u. z ) ) } $. $}
${ $v y b $. v33h181.0 $f setvar y $. v33h181.1 $f setvar b $. $d b y $. df-nnc $a |- Nn = |^| { b | ( 0c e. b /\ A. y e. b ( y +c 1c ) e. b ) } $. $}
${ df-fin $a |- Fin = U. Nn $. $}
${ clefin $a class <_[fin] $. $}
${ cltfin $a class <[fin] $. $}
${ $v A $. v33h185.0 $f class A $. cncfin $a class Nc[fin] A $. $}
${ $v A $. v33h186.0 $f class A $. ctfin $a class _T[fin] A $. $}
${ cevenfin $a class Even[fin] $. $}
${ coddfin $a class Odd[fin] $. $}
${ $v A B $. v33h189.0 $f class A $. v33h189.1 $f class B $. wsfin $a wff _S[fin] ( A , B ) $. $}
${ cspfin $a class Sp[fin] $. $}
${ $v x y z w $. v33h191.0 $f setvar x $. v33h191.1 $f setvar y $. v33h191.2 $f setvar z $. v33h191.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. df-lefin $a |- <_[fin] = { x | E. y E. z ( x = << y , z >> /\ E. w e. Nn z = ( y +c w ) ) } $. $}
${ $v x m n p $. v33h192.0 $f setvar x $. v33h192.1 $f setvar m $. v33h192.2 $f setvar n $. v33h192.3 $f setvar p $. $d m n $. $d m p $. $d m x $. $d n p $. $d n x $. $d p x $. df-ltfin $a |- <[fin] = { x | E. m E. n ( x = << m , n >> /\ ( m =/= (/) /\ E. p e. Nn n = ( ( m +c p ) +c 1c ) ) ) } $. $}
${ $v x A $. v33h193.0 $f setvar x $. v33h193.1 $f class A $. $d A x $. df-ncfin $a |- Nc[fin] A = ( iota x ( x e. Nn /\ A e. x ) ) $. $}
${ $v n M a $. v33h194.0 $f setvar n $. v33h194.1 $f class M $. v33h194.2 $f setvar a $. $d M a $. $d M n $. $d a n $. df-tfin $a |- _T[fin] M = if ( M = (/) , (/) , ( iota n ( n e. Nn /\ E. a e. M ~P1 a e. n ) ) ) $. $}
${ $v x n $. v33h195.0 $f setvar x $. v33h195.1 $f setvar n $. $d n x $. df-evenfin $a |- Even[fin] = { x | ( E. n e. Nn x = ( n +c n ) /\ x =/= (/) ) } $. $}
${ $v x n $. v33h196.0 $f setvar x $. v33h196.1 $f setvar n $. $d n x $. df-oddfin $a |- Odd[fin] = { x | ( E. n e. Nn x = ( ( n +c n ) +c 1c ) /\ x =/= (/) ) } $. $}
${ $v M N a $. v33h197.0 $f class M $. v33h197.1 $f class N $. v33h197.2 $f setvar a $. $d M a $. $d N a $. df-sfin $a |- ( _S[fin] ( M , N ) <-> ( M e. Nn /\ N e. Nn /\ E. a ( ~P1 a e. M /\ ~P a e. N ) ) ) $. $}
${ $v x z a $. v33h198.0 $f setvar x $. v33h198.1 $f setvar z $. v33h198.2 $f setvar a $. $d a x $. $d a z $. $d x z $. df-spfin $a |- Sp[fin] = |^| { a | ( Nc[fin] _V e. a /\ A. x e. a A. z ( _S[fin] ( z , x ) -> z e. a ) ) } $. $}
${ $v A B $. v33h199.0 $f class A $. v33h199.1 $f class B $. cop $a class <. A , B >. $. $}
${ $v A $. v33h200.0 $f class A $. cphi $a class Phi A $. $}
${ $v A $. v33h201.0 $f class A $. cproj1 $a class Proj1 A $. $}
${ $v A $. v33h202.0 $f class A $. cproj2 $a class Proj2 A $. $}
${ $v x y A $. v33h203.0 $f setvar x $. v33h203.1 $f setvar y $. v33h203.2 $f class A $. $d A x $. $d A y $. $d x y $. df-phi $a |- Phi A = { y | E. x e. A y = if ( x e. Nn , ( x +c 1c ) , x ) } $. $}
${ $v x y A B $. v33h204.0 $f setvar x $. v33h204.1 $f setvar y $. v33h204.2 $f class A $. v33h204.3 $f class B $. $d A x $. $d A y $. $d B x $. $d B y $. $d x y $. df-op $a |- <. A , B >. = ( { x | E. y e. A x = Phi y } u. { x | E. y e. B x = ( Phi y u. { 0c } ) } ) $. $}
${ $v x A $. v33h205.0 $f setvar x $. v33h205.1 $f class A $. $d A x $. df-proj1 $a |- Proj1 A = { x | Phi x e. A } $. $}
${ $v x A $. v33h206.0 $f setvar x $. v33h206.1 $f class A $. $d A x $. df-proj2 $a |- Proj2 A = { x | ( Phi x u. { 0c } ) e. A } $. $}
${ $v ph x y $. v33h207.0 $f wff ph $. v33h207.1 $f setvar x $. v33h207.2 $f setvar y $. copab $a class { <. x , y >. | ph } $. $}
${ $v ph x y z $. v33h208.0 $f wff ph $. v33h208.1 $f setvar x $. v33h208.2 $f setvar y $. v33h208.3 $f setvar z $. $d ph z $. $d x z $. $d y z $. df-opab $a |- { <. x , y >. | ph } = { z | E. x E. y ( z = <. x , y >. /\ ph ) } $. $}
${ $v A B R $. v33h209.0 $f class A $. v33h209.1 $f class B $. v33h209.2 $f class R $. wbr $a wff A R B $. $}
${ $v A B R $. v33h210.0 $f class A $. v33h210.1 $f class B $. v33h210.2 $f class R $. df-br $a |- ( A R B <-> <. A , B >. e. R ) $. $}
${ c1st $a class 1st $. $}
${ cswap $a class Swap $. $}
${ csset $a class _S $. $}
${ $v A $. v33h214.0 $f class A $. csi $a class SI A $. $}
${ $v A B $. v33h215.0 $f class A $. v33h215.1 $f class B $. ccom $a class ( A o. B ) $. $}
${ $v A B $. v33h216.0 $f class A $. v33h216.1 $f class B $. cima $a class ( A " B ) $. $}
${ $v x y z $. v33h217.0 $f setvar x $. v33h217.1 $f setvar y $. v33h217.2 $f setvar z $. $d x y $. $d x z $. $d y z $. df-1st $a |- 1st = { <. x , y >. | E. z x = <. y , z >. } $. $}
${ $v x y z w $. v33h218.0 $f setvar x $. v33h218.1 $f setvar y $. v33h218.2 $f setvar z $. v33h218.3 $f setvar w $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. df-swap $a |- Swap = { <. x , y >. | E. z E. w ( x = <. z , w >. /\ y = <. w , z >. ) } $. $}
${ $v x y $. v33h219.0 $f setvar x $. v33h219.1 $f setvar y $. $d x y $. df-sset $a |- _S = { <. x , y >. | x C_ y } $. $}
${ $v x y z A B $. v33h220.0 $f setvar x $. v33h220.1 $f setvar y $. v33h220.2 $f setvar z $. v33h220.3 $f class A $. v33h220.4 $f class B $. $d A x $. $d A y $. $d A z $. $d B x $. $d B y $. $d B z $. $d x y $. $d x z $. $d y z $. df-co $a |- ( A o. B ) = { <. x , y >. | E. z ( x B z /\ z A y ) } $. $}
${ $v x y A B $. v33h221.0 $f setvar x $. v33h221.1 $f setvar y $. v33h221.2 $f class A $. v33h221.3 $f class B $. $d A x $. $d A y $. $d B x $. $d B y $. $d x y $. df-ima $a |- ( A " B ) = { x | E. y e. B y A x } $. $}
${ $v x y z w A $. v33h222.0 $f setvar x $. v33h222.1 $f setvar y $. v33h222.2 $f setvar z $. v33h222.3 $f setvar w $. v33h222.4 $f class A $. $d A w $. $d A x $. $d A y $. $d A z $. $d w x $. $d w y $. $d w z $. $d x y $. $d x z $. $d y z $. df-si $a |- SI A = { <. x , y >. | E. z E. w ( x = { z } /\ y = { w } /\ z A w ) } $. $}
${ cep $a class _E $. $}
${ cid $a class _I $. $}
${ $v x y $. v33h225.0 $f setvar x $. v33h225.1 $f setvar y $. $d x y $. df-eprel $a |- _E = { <. x , y >. | x e. y } $. $}
${ $v x y $. v33h226.0 $f setvar x $. v33h226.1 $f setvar y $. $d x y $. df-id $a |- _I = { <. x , y >. | x = y } $. $}
${ $v A B $. v33h227.0 $f class A $. v33h227.1 $f class B $. cxp $a class ( A X. B ) $. $}
${ $v A $. v33h228.0 $f class A $. ccnv $a class `' A $. $}
${ $v A $. v33h229.0 $f class A $. cdm $a class dom A $. $}
${ $v A $. v33h230.0 $f class A $. crn $a class ran A $. $}
${ $v A B $. v33h231.0 $f class A $. v33h231.1 $f class B $. cres $a class ( A |` B ) $. $}
${ $v A $. v33h232.0 $f class A $. wfun $a wff Fun A $. $}
${ $v A B $. v33h233.0 $f class A $. v33h233.1 $f class B $. wfn $a wff A Fn B $. $}
${ $v A B F $. v33h234.0 $f class A $. v33h234.1 $f class B $. v33h234.2 $f class F $. wf $a wff F : A --> B $. $}
${ $v A B F $. v33h235.0 $f class A $. v33h235.1 $f class B $. v33h235.2 $f class F $. wf1 $a wff F : A -1-1-> B $. $}
${ $v A B F $. v33h236.0 $f class A $. v33h236.1 $f class B $. v33h236.2 $f class F $. wfo $a wff F : A -onto-> B $. $}
${ $v A B F $. v33h237.0 $f class A $. v33h237.1 $f class B $. v33h237.2 $f class F $. wf1o $a wff F : A -1-1-onto-> B $. $}
${ $v A F $. v33h238.0 $f class A $. v33h238.1 $f class F $. cfv $a class ( F ` A ) $. $}
${ $v A B R S H $. v33h239.0 $f class A $. v33h239.1 $f class B $. v33h239.2 $f class R $. v33h239.3 $f class S $. v33h239.4 $f class H $. wiso $a wff H Isom R , S ( A , B ) $. $}
${ c2nd $a class 2nd $. $}
${ $v x y A B $. v33h241.0 $f setvar x $. v33h241.1 $f setvar y $. v33h241.2 $f class A $. v33h241.3 $f class B $. $d A x $. $d A y $. $d B x $. $d B y $. $d x y $. df-xp $a |- ( A X. B ) = { <. x , y >. | ( x e. A /\ y e. B ) } $. $}
${ $v x y A $. v33h242.0 $f setvar x $. v33h242.1 $f setvar y $. v33h242.2 $f class A $. $d A x $. $d A y $. $d x y $. df-cnv $a |- `' A = { <. x , y >. | y A x } $. $}
${ $v A $. v33h243.0 $f class A $. df-rn $a |- ran A = ( A " _V ) $. $}
${ $v A $. v33h244.0 $f class A $. df-dm $a |- dom A = ran `' A $. $}
${ $v A B $. v33h245.0 $f class A $. v33h245.1 $f class B $. df-res $a |- ( A |` B ) = ( A i^i ( B X. _V ) ) $. $}
${ $v A $. v33h246.0 $f class A $. df-fun $a |- ( Fun A <-> ( A o. `' A ) C_ _I ) $. $}
${ $v A B $. v33h247.0 $f class A $. v33h247.1 $f class B $. df-fn $a |- ( A Fn B <-> ( Fun A /\ dom A = B ) ) $. $}
${ $v A B F $. v33h248.0 $f class A $. v33h248.1 $f class B $. v33h248.2 $f class F $. df-f $a |- ( F : A --> B <-> ( F Fn A /\ ran F C_ B ) ) $. $}
${ $v A B F $. v33h249.0 $f class A $. v33h249.1 $f class B $. v33h249.2 $f class F $. df-f1 $a |- ( F : A -1-1-> B <-> ( F : A --> B /\ Fun `' F ) ) $. $}
${ $v A B F $. v33h250.0 $f class A $. v33h250.1 $f class B $. v33h250.2 $f class F $. df-fo $a |- ( F : A -onto-> B <-> ( F Fn A /\ ran F = B ) ) $. $}
${ $v A B F $. v33h251.0 $f class A $. v33h251.1 $f class B $. v33h251.2 $f class F $. df-f1o $a |- ( F : A -1-1-onto-> B <-> ( F : A -1-1-> B /\ F : A -onto-> B ) ) $. $}
${ $v x A F $. v33h252.0 $f setvar x $. v33h252.1 $f class A $. v33h252.2 $f class F $. $d A x $. $d F x $. df-fv $a |- ( F ` A ) = ( iota x A F x ) $. $}
${ $v x y A B R S H $. v33h253.0 $f setvar x $. v33h253.1 $f setvar y $. v33h253.2 $f class A $. v33h253.3 $f class B $. v33h253.4 $f class R $. v33h253.5 $f class S $. v33h253.6 $f class H $. $d A x $. $d A y $. $d B x $. $d B y $. $d H x $. $d H y $. $d R x $. $d R y $. $d S x $. $d S y $. $d x y $. df-iso $a |- ( H Isom R , S ( A , B ) <-> ( H : A -1-1-onto-> B /\ A. x e. A A. y e. A ( x R y <-> ( H ` x ) S ( H ` y ) ) ) ) $. $}
${ $v x y z $. v33h254.0 $f setvar x $. v33h254.1 $f setvar y $. v33h254.2 $f setvar z $. $d x y $. $d x z $. $d y z $. df-2nd $a |- 2nd = { <. x , y >. | E. z x = <. z , y >. } $. $}
${ $v A B F $. v33h255.0 $f class A $. v33h255.1 $f class B $. v33h255.2 $f class F $. co $a class ( A F B ) $. $}
${ $v A B F $. v33h256.0 $f class A $. v33h256.1 $f class B $. v33h256.2 $f class F $. df-ov $a |- ( A F B ) = ( F ` <. A , B >. ) $. $}
${ $v ph x y z $. v33h257.0 $f wff ph $. v33h257.1 $f setvar x $. v33h257.2 $f setvar y $. v33h257.3 $f setvar z $. coprab $a class { <. <. x , y >. , z >. | ph } $. $}
${ $v ph x y z w $. v33h258.0 $f wff ph $. v33h258.1 $f setvar x $. v33h258.2 $f setvar y $. v33h258.3 $f setvar z $. v33h258.4 $f setvar w $. $d ph w $. $d w x $. $d w y $. $d w z $. df-oprab $a |- { <. <. x , y >. , z >. | ph } = { w | E. x E. y E. z ( w = <. <. x , y >. , z >. /\ ph ) } $. $}
${ $v x A B $. v33h259.0 $f setvar x $. v33h259.1 $f class A $. v33h259.2 $f class B $. cmpt $a class ( x e. A |-> B ) $. $}
${ $v x y A B $. v33h260.0 $f setvar x $. v33h260.1 $f setvar y $. v33h260.2 $f class A $. v33h260.3 $f class B $. $d A y $. $d B y $. $d x y $. df-mpt $a |- ( x e. A |-> B ) = { <. x , y >. | ( x e. A /\ y = B ) } $. $}
${ $v x y A B C $. v33h261.0 $f setvar x $. v33h261.1 $f setvar y $. v33h261.2 $f class A $. v33h261.3 $f class B $. v33h261.4 $f class C $. cmpt2 $a class ( x e. A , y e. B |-> C ) $. $}
${ $v x y z A B C $. v33h262.0 $f setvar x $. v33h262.1 $f setvar y $. v33h262.2 $f setvar z $. v33h262.3 $f class A $. v33h262.4 $f class B $. v33h262.5 $f class C $. $d A z $. $d B z $. $d C z $. $d x z $. $d y z $. df-mpt2 $a |- ( x e. A , y e. B |-> C ) = { <. <. x , y >. , z >. | ( ( x e. A /\ y e. B ) /\ z = C ) } $. $}
${ $v A B $. v33h263.0 $f class A $. v33h263.1 $f class B $. ctxp $a class ( A (x) B ) $. $}
${ $v A B $. v33h264.0 $f class A $. v33h264.1 $f class B $. df-txp $a |- ( A (x) B ) = ( ( `' 1st o. A ) i^i ( `' 2nd o. B ) ) $. $}
${ $v A B $. v33h265.0 $f class A $. v33h265.1 $f class B $. cpprod $a class PProd ( A , B ) $. $}
${ $v A B $. v33h266.0 $f class A $. v33h266.1 $f class B $. df-pprod $a |- PProd ( A , B ) = ( ( A o. 1st ) (x) ( B o. 2nd ) ) $. $}
${ $v A $. v33h267.0 $f class A $. cfix $a class Fix A $. $}
${ $v A $. v33h268.0 $f class A $. df-fix $a |- Fix A = ran ( A i^i _I ) $. $}
${ ccup $a class Cup $. $}
${ $v x y $. v33h270.0 $f setvar x $. v33h270.1 $f setvar y $. $d x y $. df-cup $a |- Cup = ( x e. _V , y e. _V |-> ( x u. y ) ) $. $}
${ cdisj $a class Disj $. $}
${ $v x y $. v33h272.0 $f setvar x $. v33h272.1 $f setvar y $. $d x y $. df-disj $a |- Disj = { <. x , y >. | ( x i^i y ) = (/) } $. $}
${ caddcfn $a class AddC $. $}
${ $v x y $. v33h274.0 $f setvar x $. v33h274.1 $f setvar y $. $d x y $. df-addcfn $a |- AddC = ( x e. _V , y e. _V |-> ( x +c y ) ) $. $}
${ ccompose $a class Compose $. $}
${ $v x y $. v33h276.0 $f setvar x $. v33h276.1 $f setvar y $. $d x y $. df-compose $a |- Compose = ( x e. _V , y e. _V |-> ( x o. y ) ) $. $}
${ $v A $. v33h277.0 $f class A $. cins2 $a class Ins2 A $. $}
${ $v A $. v33h278.0 $f class A $. df-ins2 $a |- Ins2 A = ( _V (x) A ) $. $}
${ $v A $. v33h279.0 $f class A $. cins3 $a class Ins3 A $. $}
${ $v A $. v33h280.0 $f class A $. df-ins3 $a |- Ins3 A = ( A (x) _V ) $. $}
${ $v A $. v33h281.0 $f class A $. cimage $a class Image A $. $}
${ $v A $. v33h282.0 $f class A $. df-image $a |- Image A = ~ ( ( Ins2 _S (+) Ins3 ( _S o. `' SI A ) ) " 1c ) $. $}
${ $v A $. v33h283.0 $f class A $. cins4 $a class Ins4 A $. $}
${ $v A $. v33h284.0 $f class A $. df-ins4 $a |- Ins4 A = ( `' ( 1st (x) ( ( 1st o. 2nd ) (x) ( ( 1st o. 2nd ) o. 2nd ) ) ) " A ) $. $}
${ $v A $. v33h285.0 $f class A $. csi3 $a class SI_3 A $. $}
${ $v A $. v33h286.0 $f class A $. df-si3 $a |- SI_3 A = ( ( SI 1st (x) ( SI ( 1st o. 2nd ) (x) SI ( 2nd o. 2nd ) ) ) " ~P1 A ) $. $}
${ cfuns $a class Funs $. $}
${ $v f $. v33h288.0 $f setvar f $. df-funs $a |- Funs = { f | Fun f } $. $}
${ cfns $a class Fns $. $}
${ $v f a $. v33h290.0 $f setvar f $. v33h290.1 $f setvar a $. $d a f $. df-fns $a |- Fns = { <. f , a >. | f Fn a } $. $}
${ ccross $a class Cross $. $}
${ $v x y $. v33h292.0 $f setvar x $. v33h292.1 $f setvar y $. $d x y $. df-cross $a |- Cross = ( x e. _V , y e. _V |-> ( x X. y ) ) $. $}
${ cpw1fn $a class Pw1Fn $. $}
${ $v x $. v33h294.0 $f setvar x $. df-pw1fn $a |- Pw1Fn = ( x e. 1c |-> ~P1 U. x ) $. $}
${ $v F $. v33h295.0 $f class F $. cfullfun $a class FullFun F $. $}
${ $v F $. v33h296.0 $f class F $. df-fullfun $a |- FullFun F = ( ( ( _I o. F ) \ ( ~ _I o. F ) ) u. ( ~ dom ( ( _I o. F ) \ ( ~ _I o. F ) ) X. { (/) } ) ) $. $}
${ cdomfn $a class Dom $. $}
${ $v x $. v33h298.0 $f setvar x $. df-domfn $a |- Dom = ( x e. _V |-> dom x ) $. $}
${ cranfn $a class Ran $. $}
${ $v x $. v33h300.0 $f setvar x $. df-ranfn $a |- Ran = ( x e. _V |-> ran x ) $. $}
${ $v A R $. v33h301.0 $f class A $. v33h301.1 $f class R $. cclos1 $a class Clos1 ( A , R ) $. $}
${ $v R S a $. v33h302.0 $f class R $. v33h302.1 $f class S $. v33h302.2 $f setvar a $. $d R a $. $d S a $. df-clos1 $a |- Clos1 ( S , R ) = |^| { a | ( S C_ a /\ ( R " a ) C_ a ) } $. $}
${ ctrans $a class Trans $. $}
${ cref $a class Ref $. $}
${ cantisym $a class Antisym $. $}
${ cpartial $a class Po $. $}
${ cconnex $a class Connex $. $}
${ cstrict $a class Or $. $}
${ cfound $a class Fr $. $}
${ cwe $a class We $. $}
${ cext $a class Ext $. $}
${ csym $a class Sym $. $}
${ cer $a class Er $. $}
${ $v x y z r a $. v33h314.0 $f setvar x $. v33h314.1 $f setvar y $. v33h314.2 $f setvar z $. v33h314.3 $f setvar r $. v33h314.4 $f setvar a $. $d a r $. $d a x $. $d a y $. $d a z $. $d r x $. $d r y $. $d r z $. $d x y $. $d x z $. $d y z $. df-trans $a |- Trans = { <. r , a >. | A. x e. a A. y e. a A. z e. a ( ( x r y /\ y r z ) -> x r z ) } $. $}
${ $v x r a $. v33h315.0 $f setvar x $. v33h315.1 $f setvar r $. v33h315.2 $f setvar a $. $d a r $. $d a x $. $d r x $. df-ref $a |- Ref = { <. r , a >. | A. x e. a x r x } $. $}
${ $v x y r a $. v33h316.0 $f setvar x $. v33h316.1 $f setvar y $. v33h316.2 $f setvar r $. v33h316.3 $f setvar a $. $d a r $. $d a x $. $d a y $. $d r x $. $d r y $. $d x y $. df-antisym $a |- Antisym = { <. r , a >. | A. x e. a A. y e. a ( ( x r y /\ y r x ) -> x = y ) } $. $}
${ df-partial $a |- Po = ( ( Ref i^i Trans ) i^i Antisym ) $. $}
${ $v x y r a $. v33h318.0 $f setvar x $. v33h318.1 $f setvar y $. v33h318.2 $f setvar r $. v33h318.3 $f setvar a $. $d a r $. $d a x $. $d a y $. $d r x $. $d r y $. $d x y $. df-connex $a |- Connex = { <. r , a >. | A. x e. a A. y e. a ( x r y \/ y r x ) } $. $}
${ df-strict $a |- Or = ( Po i^i Connex ) $. $}
${ $v x y z r a $. v33h320.0 $f setvar x $. v33h320.1 $f setvar y $. v33h320.2 $f setvar z $. v33h320.3 $f setvar r $. v33h320.4 $f setvar a $. $d a r $. $d a x $. $d a y $. $d a z $. $d r x $. $d r y $. $d r z $. $d x y $. $d x z $. $d y z $. df-found $a |- Fr = { <. r , a >. | A. x ( ( x C_ a /\ x =/= (/) ) -> E. z e. x A. y e. x ( y r z -> y = z ) ) } $. $}
${ df-we $a |- We = ( Or i^i Fr ) $. $}
${ $v x y z r a $. v33h322.0 $f setvar x $. v33h322.1 $f setvar y $. v33h322.2 $f setvar z $. v33h322.3 $f setvar r $. v33h322.4 $f setvar a $. $d a r $. $d a x $. $d a y $. $d a z $. $d r x $. $d r y $. $d r z $. $d x y $. $d x z $. $d y z $. df-ext $a |- Ext = { <. r , a >. | A. x e. a A. y e. a ( A. z e. a ( z r x <-> z r y ) -> x = y ) } $. $}
${ $v x y r a $. v33h323.0 $f setvar x $. v33h323.1 $f setvar y $. v33h323.2 $f setvar r $. v33h323.3 $f setvar a $. $d a r $. $d a x $. $d a y $. $d r x $. $d r y $. $d x y $. df-sym $a |- Sym = { <. r , a >. | A. x e. a A. y e. a ( x r y -> y r x ) } $. $}
${ df-er $a |- Er = ( Sym i^i Trans ) $. $}
${ $v A R $. v33h325.0 $f class A $. v33h325.1 $f class R $. cec $a class [ A ] R $. $}
${ $v A R $. v33h326.0 $f class A $. v33h326.1 $f class R $. cqs $a class ( A /. R ) $. $}
${ $v A R $. v33h327.0 $f class A $. v33h327.1 $f class R $. df-ec $a |- [ A ] R = ( R " { A } ) $. $}
${ $v x y A R $. v33h328.0 $f setvar x $. v33h328.1 $f setvar y $. v33h328.2 $f class A $. v33h328.3 $f class R $. $d A x $. $d A y $. $d R x $. $d R y $. $d x y $. df-qs $a |- ( A /. R ) = { y | E. x e. A y = [ x ] R } $. $}
${ cmap $a class ^m $. $}
${ cpm $a class ^pm $. $}
${ $v x y f $. v33h331.0 $f setvar x $. v33h331.1 $f setvar y $. v33h331.2 $f setvar f $. $d f x $. $d f y $. $d x y $. df-map $a |- ^m = ( x e. _V , y e. _V |-> { f | f : y --> x } ) $. $}
${ $v x y f $. v33h332.0 $f setvar x $. v33h332.1 $f setvar y $. v33h332.2 $f setvar f $. $d f x $. $d f y $. $d x y $. df-pm $a |- ^pm = ( x e. _V , y e. _V |-> { f e. ~P ( y X. x ) | Fun f } ) $. $}
${ cen $a class ~~ $. $}
${ $v x y f $. v33h334.0 $f setvar x $. v33h334.1 $f setvar y $. v33h334.2 $f setvar f $. $d f x $. $d f y $. $d x y $. df-en $a |- ~~ = { <. x , y >. | E. f f : x -1-1-onto-> y } $. $}
${ cncs $a class NC $. $}
${ clec $a class <_c $. $}
${ cltc $a class <c $. $}
${ $v A $. v33h338.0 $f class A $. cnc $a class Nc A $. $}
${ cmuc $a class .c $. $}
${ $v A $. v33h340.0 $f class A $. ctc $a class T_c A $. $}
${ c2c $a class 2c $. $}
${ c3c $a class 3c $. $}
${ cce $a class ^c $. $}
${ ctcfn $a class TcFn $. $}
${ df-ncs $a |- NC = ( _V /. ~~ ) $. $}
${ $v x y a b $. v33h346.0 $f setvar x $. v33h346.1 $f setvar y $. v33h346.2 $f setvar a $. v33h346.3 $f setvar b $. $d a b $. $d a x $. $d a y $. $d b x $. $d b y $. $d x y $. df-lec $a |- <_c = { <. a , b >. | E. x e. a E. y e. b x C_ y } $. $}
${ df-ltc $a |- <c = ( <_c \ _I ) $. $}
${ $v A $. v33h348.0 $f class A $. df-nc $a |- Nc A = [ A ] ~~ $. $}
${ $v g m n a b $. v33h349.0 $f setvar g $. v33h349.1 $f setvar m $. v33h349.2 $f setvar n $. v33h349.3 $f setvar a $. v33h349.4 $f setvar b $. $d a b $. $d a g $. $d a m $. $d a n $. $d b g $. $d b m $. $d b n $. $d g m $. $d g n $. $d m n $. df-muc $a |- .c = ( m e. NC , n e. NC |-> { a | E. b e. m E. g e. n a ~~ ( b X. g ) } ) $. $}
${ $v x A b $. v33h350.0 $f setvar x $. v33h350.1 $f class A $. v33h350.2 $f setvar b $. $d A b $. $d A x $. $d b x $. df-tc $a |- T_c A = ( iota b ( b e. NC /\ E. x e. A b = Nc ~P1 x ) ) $. $}
${ df-2c $a |- 2c = Nc { (/) , _V } $. $}
${ df-3c $a |- 3c = Nc { (/) , _V , ( _V \ { (/) } ) } $. $}
${ $v g m n a b $. v33h353.0 $f setvar g $. v33h353.1 $f setvar m $. v33h353.2 $f setvar n $. v33h353.3 $f setvar a $. v33h353.4 $f setvar b $. $d a b $. $d a g $. $d a m $. $d a n $. $d b g $. $d b m $. $d b n $. $d g m $. $d g n $. $d m n $. df-ce $a |- ^c = ( n e. NC , m e. NC |-> { g | E. a E. b ( ~P1 a e. n /\ ~P1 b e. m /\ g ~~ ( a ^m b ) ) } ) $. $}
${ $v x $. v33h354.0 $f setvar x $. df-tcfn $a |- TcFn = ( x e. 1c |-> T_c U. x ) $. $}
${ cspac $a class Sp[ac] $. $}
${ $v x y m $. v33h356.0 $f setvar x $. v33h356.1 $f setvar y $. v33h356.2 $f setvar m $. $d m x $. $d m y $. $d x y $. df-spac $a |- Sp[ac] = ( m e. NC |-> Clos1 ( { m } , { <. x , y >. | ( x e. NC /\ y e. NC /\ y = ( 2c ^c x ) ) } ) ) $. $}
${ $v F I $. v33h357.0 $f class F $. v33h357.1 $f class I $. cfrec $a class FRec ( F , I ) $. $}
${ $v x F I $. v33h358.0 $f setvar x $. v33h358.1 $f class F $. v33h358.2 $f class I $. $d F x $. $d I x $. df-frec $a |- FRec ( F , I ) = Clos1 ( { <. 0c , I >. } , PProd ( ( x e. _V |-> ( x +c 1c ) ) , F ) ) $. $}
${ ccan $a class Can $. $}
${ $v x $. v33h360.0 $f setvar x $. df-can $a |- Can = { x | ~P1 x ~~ x } $. $}
${ cscan $a class SCan $. $}
${ $v x y $. v33h362.0 $f setvar x $. v33h362.1 $f setvar y $. $d x y $. df-scan $a |- SCan = { x | ( y e. x |-> { y } ) e. _V } $. $}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.0.v0 $f setvar v33v0 $.
record.0.v1 $f setvar v33v1 $.
record.0.v2 $f setvar v33v2 $.
record.0.v3 $f setvar v33v3 $.
record.0.v4 $f setvar v33v4 $.
record.0.v5 $f setvar v33v5 $.
record.0.v6 $f setvar v33v6 $.
record.0.v7 $f setvar v33v7 $.
record.0.v8 $f wff v33v8 $.
record.0.v9 $f wff v33v9 $.
record.0.h0 $e |- v33v9 $.
record.0.h1 $e |- ( v33v9 -> A. v33v2 v33v8 ) $.
record.0 $p |- A. v33v0 A. v33v1 A. v33v2 A. v33v3 A. v33v4 A. v33v5 A. v33v6 A. v33v7 v33v8 $=
  record.0.v8 record.0.v7 wal record.0.v6 wal record.0.v5 wal record.0.v4 wal record.0.v3 wal record.0.v2 wal record.0.v1 wal record.0.v0 record.0.v8 record.0.v7 wal record.0.v6 wal record.0.v5
  wal record.0.v4 wal record.0.v3 wal record.0.v2 wal record.0.v1 record.0.v8 record.0.v7 wal record.0.v6 wal record.0.v5 wal record.0.v4 wal record.0.v3 wal record.0.v2 record.0.v8 record.0.v7
  wal record.0.v6 wal record.0.v5 wal record.0.v4 wal record.0.v3 record.0.v8 record.0.v7 wal record.0.v6 wal record.0.v5 wal record.0.v4 record.0.v8 record.0.v7 wal record.0.v6 wal record.0.v5
  record.0.v8 record.0.v7 wal record.0.v6 record.0.v8 record.0.v7 record.0.v8 record.0.v2 wal record.0.v8 record.0.v9 record.0.v8 record.0.v2 wal record.0.h0 record.0.h1 ax-mp record.0.v8 record.0.v2 ax-4 ax-mp ax-gen
  ax-gen ax-gen ax-gen ax-gen ax-gen ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.1.v0 $f setvar v33v0 $.
record.1.v1 $f setvar v33v1 $.
record.1.v2 $f setvar v33v2 $.
record.1.v3 $f setvar v33v3 $.
record.1.v4 $f class v33v4 $.
record.1.v5 $f setvar v33v5 $.
record.1.v6 $f setvar v33v6 $.
record.1.v7 $f setvar v33v7 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
record.1.h0 $e |- ( A. v33v3 `'_k v33v4 = { v33v5 | E. v33v6 E. v33v7 ( v33v5 = << v33v6 , v33v7 >> /\ << v33v7 , v33v6 >> e. v33v4 ) } -> v33v0 = v33v2 ) $.
record.1 $p |- ( v33v0 e. v33v1 -> v33v2 e. v33v1 ) $=
  record.1.v0 cv record.1.v2 cv wceq record.1.v0 cv record.1.v1 cv wcel record.1.v2 cv record.1.v1 cv wcel wi record.1.v4 ccnvk record.1.v5 cv record.1.v6 cv
  record.1.v7 cv copk wceq record.1.v7 cv record.1.v6 cv copk record.1.v4 wcel wa record.1.v7 wex record.1.v6 wex record.1.v5 cab wceq record.1.v3 wal record.1.v0
  cv record.1.v2 cv wceq record.1.v4 ccnvk record.1.v5 cv record.1.v6 cv record.1.v7 cv copk wceq record.1.v7 cv record.1.v6 cv copk record.1.v4 wcel wa
  record.1.v7 wex record.1.v6 wex record.1.v5 cab wceq record.1.v3 record.1.v5 record.1.v6 record.1.v7 record.1.v4 df-cnvk ax-gen record.1.h0 ax-mp record.1.v0 record.1.v2 record.1.v1 ax-13 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.2.v0 $f setvar v33v0 $.
record.2.v1 $f wff v33v1 $.
record.2.v2 $f setvar v33v2 $.
record.2.v3 $f setvar v33v3 $.
record.2.v4 $f setvar v33v4 $.
record.2.v5 $f setvar v33v5 $.
record.2.v6 $f setvar v33v6 $.
record.2.v7 $f setvar v33v7 $.
$d v33v7 v33v6 $.
record.2.h0 $e |- ( v33v2 = v33v3 -> A. v33v2 ( v33v4 = v33v5 -> A. v33v4 ( Odd[fin] = { v33v6 | ( E. v33v7 e. Nn v33v6 = ( ( v33v7 +c v33v7 ) +c 1c ) /\ v33v6 =/= (/) ) } -> v33v1 ) ) ) $.
record.2 $p |- A. v33v0 v33v1 $=
  record.2.v1 record.2.v0 coddfin record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa record.2.v6
  cab wceq record.2.v1 record.2.v6 record.2.v7 df-oddfin record.2.v4 cv record.2.v5 cv wceq coddfin record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq
  record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa record.2.v6 cab wceq record.2.v1 wi record.2.v4 wal wi record.2.v4 wal coddfin record.2.v6 cv record.2.v7
  cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa record.2.v6 cab wceq record.2.v1 wi record.2.v4 cv
  record.2.v5 cv wceq coddfin record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa
  record.2.v6 cab wceq record.2.v1 wi record.2.v4 wal wi record.2.v4 record.2.v2 cv record.2.v3 cv wceq record.2.v4 cv record.2.v5 cv wceq coddfin record.2.v6 cv
  record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa record.2.v6 cab wceq record.2.v1 wi record.2.v4
  wal wi record.2.v2 wal wi record.2.v2 wal record.2.v4 cv record.2.v5 cv wceq coddfin record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc
  wceq record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa record.2.v6 cab wceq record.2.v1 wi record.2.v4 wal wi record.2.v2 cv record.2.v3 cv wceq
  record.2.v4 cv record.2.v5 cv wceq coddfin record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc wrex record.2.v6 cv c0
  wne wa record.2.v6 cab wceq record.2.v1 wi record.2.v4 wal wi record.2.v2 wal wi record.2.v2 record.2.h0 ax-gen record.2.v4 cv record.2.v5 cv wceq coddfin
  record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc wrex record.2.v6 cv c0 wne wa record.2.v6 cab wceq record.2.v1
  wi record.2.v4 wal wi record.2.v2 record.2.v3 ax-9o ax-mp ax-gen coddfin record.2.v6 cv record.2.v7 cv record.2.v7 cv cplc c1c cplc wceq record.2.v7 cnnc
  wrex record.2.v6 cv c0 wne wa record.2.v6 cab wceq record.2.v1 wi record.2.v4 record.2.v5 ax-9o ax-mp ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.3.v0 $f wff v33v0 $.
record.3.v1 $f setvar v33v1 $.
record.3.v2 $f setvar v33v2 $.
record.3.v3 $f setvar v33v3 $.
record.3.v4 $f class v33v4 $.
record.3.h0 $e |- ( A. v33v1 A. v33v2 v33v3 = v33v4 -> v33v0 ) $.
record.3.h1 $e |- A. v33v3 v33v3 = v33v4 $.
record.3 $p |- v33v0 $=
  record.3.v3 cv record.3.v4 wceq record.3.v2 wal record.3.v1 wal record.3.v0 record.3.v3 cv record.3.v4 wceq record.3.v2 wal record.3.v1 record.3.v3 cv record.3.v4 wceq record.3.v2 record.3.v3
  cv record.3.v4 wceq record.3.v3 wal record.3.v3 cv record.3.v4 wceq record.3.h1 record.3.v3 cv record.3.v4 wceq record.3.v3 ax-4 ax-mp ax-gen ax-gen record.3.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.4.v0 $f wff v33v0 $.
record.4.v1 $f setvar v33v1 $.
record.4.v2 $f setvar v33v2 $.
record.4.v3 $f class v33v3 $.
record.4.v4 $f setvar v33v4 $.
record.4.v5 $f setvar v33v5 $.
record.4.v6 $f setvar v33v6 $.
$d v33v6 v33v5 $.
record.4.h0 $e |- ( A. v33v1 A. v33v2 v33v2 = v33v3 -> ( A. v33v4 A. v33v5 v33v5 = v33v6 -> v33v0 ) ) $.
record.4.h1 $e |- A. v33v2 v33v2 = v33v3 $.
record.4.h2 $e |- A. v33v6 v33v6 = v33v5 $.
record.4 $p |- v33v0 $=
  record.4.v5 cv record.4.v6 cv wceq record.4.v5 wal record.4.v4 wal record.4.v0 record.4.v5 cv record.4.v6 cv wceq record.4.v5 wal record.4.v4 record.4.v5 cv record.4.v6 cv
  wceq record.4.v5 record.4.v5 cv record.4.v6 cv wceq record.4.v5 wal record.4.v5 cv record.4.v6 cv wceq record.4.v6 cv record.4.v5 cv wceq record.4.v6 wal record.4.v5
  cv record.4.v6 cv wceq record.4.v5 wal record.4.h2 record.4.v6 record.4.v5 ax-10 ax-mp record.4.v5 cv record.4.v6 cv wceq record.4.v5 ax-4 ax-mp ax-gen ax-gen record.4.v2
  cv record.4.v3 wceq record.4.v2 wal record.4.v1 wal record.4.v5 cv record.4.v6 cv wceq record.4.v5 wal record.4.v4 wal record.4.v0 wi record.4.v2 cv record.4.v3 wceq
  record.4.v2 wal record.4.v1 record.4.h1 ax-gen record.4.h0 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.5.v0 $f setvar v33v0 $.
record.5.v1 $f setvar v33v1 $.
record.5.v2 $f setvar v33v2 $.
record.5.v3 $f setvar v33v3 $.
record.5.v4 $f wff v33v4 $.
record.5.v5 $f setvar v33v5 $.
$d v33v5 v33v2 $.
$d v33v4 v33v2 $.
$d v33v3 v33v2 $.
$d v33v2 v33v1 $.
$d v33v1 v33v0 $.
record.5 $p |- A. v33v0 ( v33v0 = v33v1 -> A. v33v2 A. v33v3 ( v33v4 -> A. v33v5 -. A. v33v5 -. v33v4 ) ) $=
  record.5.v0 cv record.5.v1 cv wceq record.5.v4 record.5.v4 wn record.5.v5 wal wn record.5.v5 wal wi record.5.v3 wal record.5.v2 wal wi record.5.v0 record.5.v4 record.5.v4
  wn record.5.v5 wal wn record.5.v5 wal wi record.5.v3 wal record.5.v2 wal record.5.v0 cv record.5.v1 cv wceq record.5.v4 record.5.v4 wn record.5.v5 wal wn
  record.5.v5 wal wi record.5.v3 wal record.5.v2 wal wi record.5.v4 record.5.v4 wn record.5.v5 wal wn record.5.v5 wal wi record.5.v3 wal record.5.v2 record.5.v4 record.5.v4
  wn record.5.v5 wal wn record.5.v5 wal wi record.5.v3 record.5.v4 wn record.5.v5 wal wn record.5.v5 wal wn record.5.v4 wn wi record.5.v4 record.5.v4 wn
  record.5.v5 wal wn record.5.v5 wal wi record.5.v4 wn record.5.v5 ax-6o record.5.v4 wn record.5.v5 wal wn record.5.v5 wal record.5.v4 ax-3 ax-mp ax-gen ax-gen
  record.5.v4 record.5.v4 wn record.5.v5 wal wn record.5.v5 wal wi record.5.v3 wal record.5.v2 wal record.5.v0 cv record.5.v1 cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.6.v0 $f wff v33v0 $.
record.6.v1 $f setvar v33v1 $.
record.6.v2 $f setvar v33v2 $.
record.6.v3 $f setvar v33v3 $.
record.6.h0 $e |- ( A. v33v1 A. v33v2 <c = ( <_c \ _I ) -> A. v33v3 v33v0 ) $.
record.6 $p |- v33v0 $=
  record.6.v0 record.6.v3 wal record.6.v0 cltc clec cid cdif wceq record.6.v2 wal record.6.v1 wal record.6.v0 record.6.v3 wal cltc clec cid cdif wceq record.6.v2
  wal record.6.v1 cltc clec cid cdif wceq record.6.v2 df-ltc ax-gen ax-gen record.6.h0 ax-mp record.6.v0 record.6.v3 ax-4 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.7.v0 $f setvar v33v0 $.
record.7.v1 $f wff v33v1 $.
record.7.v2 $f wff v33v2 $.
record.7.v3 $f wff v33v3 $.
record.7.v4 $f class v33v4 $.
record.7.v5 $f class v33v5 $.
record.7.v6 $f setvar v33v6 $.
record.7.v7 $f setvar v33v7 $.
record.7.v8 $f setvar v33v8 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v6 v33v7 $.
$d v33v6 v33v8 $.
$d v33v7 v33v8 $.
record.7.h0 $e |- v33v3 $.
record.7.h1 $e |- ( ( v33v4 = v33v5 <-> A. v33v6 ( v33v6 e. v33v4 <-> v33v6 e. v33v5 ) ) -> ( -. ( -. v33v2 -> -. A. v33v0 v33v1 ) -> -. v33v3 ) ) $.
record.7 $p |- ( A. v33v0 v33v1 -> A. v33v0 v33v2 ) $=
  record.7.v1 record.7.v0 wal record.7.v2 wi record.7.v0 wal record.7.v1 record.7.v0 wal record.7.v2 record.7.v0 wal wi record.7.v1 record.7.v0 wal record.7.v2 wi record.7.v0 record.7.v2 wn
  record.7.v1 record.7.v0 wal wn wi record.7.v1 record.7.v0 wal record.7.v2 wi record.7.v3 record.7.v2 wn record.7.v1 record.7.v0 wal wn wi record.7.h0 record.7.v2 wn record.7.v1
  record.7.v0 wal wn wi wn record.7.v3 wn wi record.7.v3 record.7.v2 wn record.7.v1 record.7.v0 wal wn wi wi record.7.v4 record.7.v5 wceq record.7.v6 cv
  record.7.v4 wcel record.7.v6 cv record.7.v5 wcel wb record.7.v6 wal wb record.7.v2 wn record.7.v1 record.7.v0 wal wn wi wn record.7.v3 wn wi record.7.v6
  record.7.v7 record.7.v8 record.7.v4 record.7.v5 record.7.v7 record.7.v8 record.7.v6 ax-ext df-cleq record.7.h1 ax-mp record.7.v2 wn record.7.v1 record.7.v0 wal wn wi record.7.v3 ax-3 ax-mp ax-mp
  record.7.v2 record.7.v1 record.7.v0 wal ax-3 ax-mp ax-gen record.7.v1 record.7.v2 record.7.v0 ax-5o ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.8.v0 $f setvar v33v0 $.
record.8.v1 $f wff v33v1 $.
record.8.v2 $f setvar v33v2 $.
record.8.v3 $f class v33v3 $.
record.8.h0 $e |- ( A. v33v2 ~ v33v3 = ( v33v3 -i^i v33v3 ) -> v33v1 ) $.
record.8 $p |- A. v33v0 v33v1 $=
  record.8.v1 record.8.v0 record.8.v3 ccompl record.8.v3 record.8.v3 cnin wceq record.8.v2 wal record.8.v1 record.8.v3 ccompl record.8.v3 record.8.v3 cnin wceq record.8.v2 record.8.v3 df-compl ax-gen record.8.h0
  ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.9.v0 $f wff v33v0 $.
record.9.v1 $f setvar v33v1 $.
record.9.v2 $f setvar v33v2 $.
record.9.v3 $f setvar v33v3 $.
record.9.v4 $f setvar v33v4 $.
record.9.v5 $f class v33v5 $.
record.9.v6 $f class v33v6 $.
record.9.v7 $f class v33v7 $.
$d v33v3 v33v2 $.
record.9.h0 $e |- ( A. v33v1 A. v33v2 ( v33v2 = v33v3 -> A. v33v4 ( v33v5 : v33v6 -onto-> v33v7 <-> ( v33v5 Fn v33v6 /\ ran v33v5 = v33v7 ) ) ) -> v33v0 ) $.
record.9 $p |- v33v0 $=
  record.9.v2 cv record.9.v3 cv wceq record.9.v6 record.9.v7 record.9.v5 wfo record.9.v5 record.9.v6 wfn record.9.v5 crn record.9.v7 wceq wa wb record.9.v4 wal wi record.9.v2
  wal record.9.v1 wal record.9.v0 record.9.v2 cv record.9.v3 cv wceq record.9.v6 record.9.v7 record.9.v5 wfo record.9.v5 record.9.v6 wfn record.9.v5 crn record.9.v7 wceq wa wb
  record.9.v4 wal wi record.9.v2 wal record.9.v1 record.9.v2 cv record.9.v3 cv wceq record.9.v6 record.9.v7 record.9.v5 wfo record.9.v5 record.9.v6 wfn record.9.v5 crn record.9.v7 wceq
  wa wb record.9.v4 wal wi record.9.v2 record.9.v6 record.9.v7 record.9.v5 wfo record.9.v5 record.9.v6 wfn record.9.v5 crn record.9.v7 wceq wa wb record.9.v4 wal record.9.v2
  cv record.9.v3 cv wceq record.9.v6 record.9.v7 record.9.v5 wfo record.9.v5 record.9.v6 wfn record.9.v5 crn record.9.v7 wceq wa wb record.9.v4 wal wi record.9.v6 record.9.v7
  record.9.v5 wfo record.9.v5 record.9.v6 wfn record.9.v5 crn record.9.v7 wceq wa wb record.9.v4 record.9.v6 record.9.v7 record.9.v5 df-fo ax-gen record.9.v6 record.9.v7 record.9.v5 wfo record.9.v5
  record.9.v6 wfn record.9.v5 crn record.9.v7 wceq wa wb record.9.v4 wal record.9.v2 cv record.9.v3 cv wceq ax-1 ax-mp ax-gen ax-gen record.9.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.10.v0 $f setvar v33v0 $.
record.10.v1 $f setvar v33v1 $.
record.10.v2 $f setvar v33v2 $.
record.10.v3 $f wff v33v3 $.
record.10.v4 $f setvar v33v4 $.
record.10.v5 $f wff v33v5 $.
$d v33v2 v33v1 $.
record.10 $p |- A. v33v0 A. v33v1 ( v33v1 = v33v2 -> ( v33v3 -> ( -. A. v33v4 v33v5 -> A. v33v4 -. A. v33v4 v33v5 ) ) ) $=
  record.10.v1 cv record.10.v2 cv wceq record.10.v3 record.10.v5 record.10.v4 wal wn record.10.v5 record.10.v4 wal wn record.10.v4 wal wi wi wi record.10.v1 wal record.10.v0
  record.10.v1 cv record.10.v2 cv wceq record.10.v3 record.10.v5 record.10.v4 wal wn record.10.v5 record.10.v4 wal wn record.10.v4 wal wi wi wi record.10.v1 record.10.v3 record.10.v5
  record.10.v4 wal wn record.10.v5 record.10.v4 wal wn record.10.v4 wal wi wi record.10.v1 cv record.10.v2 cv wceq record.10.v3 record.10.v5 record.10.v4 wal wn record.10.v5
  record.10.v4 wal wn record.10.v4 wal wi wi wi record.10.v5 record.10.v4 wal wn record.10.v5 record.10.v4 wal wn record.10.v4 wal wi record.10.v3 record.10.v5 record.10.v4
  wal wn record.10.v5 record.10.v4 wal wn record.10.v4 wal wi wi record.10.v5 record.10.v4 ax-6 record.10.v5 record.10.v4 wal wn record.10.v5 record.10.v4 wal wn record.10.v4
  wal wi record.10.v3 ax-1 ax-mp record.10.v3 record.10.v5 record.10.v4 wal wn record.10.v5 record.10.v4 wal wn record.10.v4 wal wi wi record.10.v1 cv record.10.v2 cv
  wceq ax-1 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.11.v0 $f setvar v33v0 $.
record.11.v1 $f wff v33v1 $.
record.11.v2 $f setvar v33v2 $.
record.11.v3 $f class v33v3 $.
record.11.v4 $f class v33v4 $.
record.11.v5 $f class v33v5 $.
record.11.v6 $f setvar v33v6 $.
record.11.v7 $f setvar v33v7 $.
record.11.h0 $e |- ( ( v33v3 : v33v4 -onto-> v33v5 <-> ( v33v3 Fn v33v4 /\ ran v33v3 = v33v5 ) ) -> v33v6 = v33v2 ) $.
record.11.h1 $e |- A. v33v7 v33v6 = v33v0 $.
record.11 $p |- ( A. v33v0 v33v1 -> A. v33v2 ( v33v2 = v33v0 -> v33v1 ) ) $=
  record.11.v2 cv record.11.v0 cv wceq record.11.v1 record.11.v0 wal record.11.v2 cv record.11.v0 cv wceq record.11.v1 wi record.11.v2 wal wi record.11.v6 cv record.11.v0 cv
  wceq record.11.v2 cv record.11.v0 cv wceq record.11.v6 cv record.11.v0 cv wceq record.11.v7 wal record.11.v6 cv record.11.v0 cv wceq record.11.h1 record.11.v6 cv record.11.v0
  cv wceq record.11.v7 ax-4 ax-mp record.11.v6 cv record.11.v2 cv wceq record.11.v6 cv record.11.v0 cv wceq record.11.v2 cv record.11.v0 cv wceq wi record.11.v4
  record.11.v5 record.11.v3 wfo record.11.v3 record.11.v4 wfn record.11.v3 crn record.11.v5 wceq wa wb record.11.v6 cv record.11.v2 cv wceq record.11.v4 record.11.v5 record.11.v3 df-fo record.11.h0
  ax-mp record.11.v6 record.11.v2 record.11.v0 ax-8 ax-mp ax-mp record.11.v1 record.11.v2 record.11.v0 ax-11 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.12.v0 $f setvar v33v0 $.
record.12.v1 $f wff v33v1 $.
record.12.v2 $f setvar v33v2 $.
record.12.v3 $f setvar v33v3 $.
record.12.v4 $f setvar v33v4 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v3 v33v2 $.
record.12.h0 $e |- ( ( v33v2 = v33v3 -> v33v1 ) -> v33v4 = v33v3 ) $.
record.12.h1 $e |- ( v33v2 = v33v3 -> v33v1 ) $.
record.12.h2 $e |- v33v4 = v33v2 $.
record.12 $p |- A. v33v0 v33v1 $=
  record.12.v1 record.12.v0 record.12.v2 cv record.12.v3 cv wceq record.12.v1 record.12.v4 cv record.12.v3 cv wceq record.12.v2 cv record.12.v3 cv wceq record.12.v2 cv record.12.v3 cv
  wceq record.12.v1 wi record.12.v4 cv record.12.v3 cv wceq record.12.h1 record.12.h0 ax-mp record.12.v4 cv record.12.v2 cv wceq record.12.v4 cv record.12.v3 cv wceq record.12.v2
  cv record.12.v3 cv wceq wi record.12.h2 record.12.v4 record.12.v2 record.12.v3 ax-8d ax-mp ax-mp record.12.h1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.13.v0 $f wff v33v0 $.
record.13.v1 $f wff v33v1 $.
record.13.v2 $f wff v33v2 $.
record.13.v3 $f setvar v33v3 $.
record.13.h0 $e |- ( v33v2 -> -. v33v0 ) $.
record.13.h1 $e |- A. v33v3 v33v2 $.
record.13 $p |- ( v33v0 -> v33v1 ) $=
  record.13.v1 wn record.13.v0 wn wi record.13.v0 record.13.v1 wi record.13.v0 wn record.13.v1 wn record.13.v0 wn wi record.13.v2 record.13.v0 wn record.13.v2 record.13.v3 wal record.13.v2
  record.13.h1 record.13.v2 record.13.v3 ax-4 ax-mp record.13.h0 ax-mp record.13.v0 wn record.13.v1 wn ax-1 ax-mp record.13.v1 record.13.v0 ax-3 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.14.v0 $f setvar v33v0 $.
record.14.v1 $f setvar v33v1 $.
record.14.v2 $f setvar v33v2 $.
record.14.v3 $f setvar v33v3 $.
record.14.v4 $f setvar v33v4 $.
record.14.v5 $f setvar v33v5 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.14.h0 $e |- ( A. v33v3 A. v33v4 Ran = ( v33v5 e. _V |-> ran v33v5 ) -> v33v0 = v33v2 ) $.
record.14 $p |- ( v33v0 = v33v1 -> v33v2 = v33v1 ) $=
  record.14.v0 cv record.14.v2 cv wceq record.14.v0 cv record.14.v1 cv wceq record.14.v2 cv record.14.v1 cv wceq wi cranfn record.14.v5 cvv record.14.v5 cv crn
  cmpt wceq record.14.v4 wal record.14.v3 wal record.14.v0 cv record.14.v2 cv wceq cranfn record.14.v5 cvv record.14.v5 cv crn cmpt wceq record.14.v4 wal record.14.v3
  cranfn record.14.v5 cvv record.14.v5 cv crn cmpt wceq record.14.v4 record.14.v5 df-ranfn ax-gen ax-gen record.14.h0 ax-mp record.14.v0 record.14.v2 record.14.v1 ax-8 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.15.v0 $f setvar v33v0 $.
record.15.v1 $f setvar v33v1 $.
record.15.v2 $f setvar v33v2 $.
record.15.v3 $f setvar v33v3 $.
record.15.v4 $f class v33v4 $.
$d v33v4 v33v3 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.15.h0 $e |- ( A. v33v3 ~ v33v4 = ( v33v4 -i^i v33v4 ) -> v33v0 = v33v2 ) $.
record.15 $p |- ( v33v0 = v33v1 -> v33v2 = v33v1 ) $=
  record.15.v0 cv record.15.v2 cv wceq record.15.v0 cv record.15.v1 cv wceq record.15.v2 cv record.15.v1 cv wceq wi record.15.v4 ccompl record.15.v4 record.15.v4 cnin wceq
  record.15.v3 wal record.15.v0 cv record.15.v2 cv wceq record.15.v4 ccompl record.15.v4 record.15.v4 cnin wceq record.15.v3 record.15.v4 df-compl ax-gen record.15.h0 ax-mp record.15.v0 record.15.v2 record.15.v1
  ax-8 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.16.v0 $f wff v33v0 $.
record.16.v1 $f setvar v33v1 $.
record.16.v2 $f wff v33v2 $.
record.16.v3 $f setvar v33v3 $.
record.16.v4 $f setvar v33v4 $.
$d v33v4 v33v3 $.
$d v33v2 v33v1 $.
record.16.h0 $e |- ( A. v33v1 ( T. <-> ( v33v2 <-> v33v2 ) ) -> ( SCan = { v33v3 | ( v33v4 e. v33v3 |-> { v33v4 } ) e. _V } -> ( SCan = { v33v3 | ( v33v4 e. v33v3 |-> { v33v4 } ) e. _V } -> v33v0 ) ) ) $.
record.16 $p |- v33v0 $=
  cscan record.16.v4 record.16.v3 cv record.16.v4 cv csn cmpt cvv wcel record.16.v3 cab wceq record.16.v0 record.16.v3 record.16.v4 df-scan cscan record.16.v4 record.16.v3 cv record.16.v4
  cv csn cmpt cvv wcel record.16.v3 cab wceq cscan record.16.v4 record.16.v3 cv record.16.v4 cv csn cmpt cvv wcel record.16.v3 cab wceq record.16.v0
  wi record.16.v3 record.16.v4 df-scan wtru record.16.v2 record.16.v2 wb wb record.16.v1 wal cscan record.16.v4 record.16.v3 cv record.16.v4 cv csn cmpt cvv wcel record.16.v3
  cab wceq cscan record.16.v4 record.16.v3 cv record.16.v4 cv csn cmpt cvv wcel record.16.v3 cab wceq record.16.v0 wi wi wtru record.16.v2 record.16.v2 wb
  wb record.16.v1 record.16.v2 df-tru ax-gen record.16.h0 ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.17.v0 $f setvar v33v0 $.
record.17.v1 $f setvar v33v1 $.
record.17.v2 $f setvar v33v2 $.
record.17.v3 $f setvar v33v3 $.
record.17.v4 $f setvar v33v4 $.
record.17.v5 $f setvar v33v5 $.
record.17.h0 $e |- ( ( v33v4 = v33v5 -> v33v5 = v33v2 ) -> ( ( v33v4 = v33v5 -> v33v5 = v33v2 ) -> v33v4 e. v33v3 ) ) $.
record.17.h1 $e |- ( v33v4 = v33v5 -> v33v5 = v33v2 ) $.
record.17.h2 $e |- v33v4 = v33v5 $.
record.17 $p |- A. v33v0 A. v33v1 v33v2 e. v33v3 $=
  record.17.v2 cv record.17.v3 cv wcel record.17.v1 wal record.17.v0 record.17.v2 cv record.17.v3 cv wcel record.17.v1 record.17.v5 cv record.17.v3 cv wcel record.17.v2 cv record.17.v3
  cv wcel record.17.v4 cv record.17.v3 cv wcel record.17.v5 cv record.17.v3 cv wcel record.17.v4 cv record.17.v5 cv wceq record.17.v5 cv record.17.v2 cv wceq
  wi record.17.v4 cv record.17.v3 cv wcel record.17.h1 record.17.v4 cv record.17.v5 cv wceq record.17.v5 cv record.17.v2 cv wceq wi record.17.v4 cv record.17.v5 cv
  wceq record.17.v5 cv record.17.v2 cv wceq wi record.17.v4 cv record.17.v3 cv wcel wi record.17.h1 record.17.h0 ax-mp ax-mp record.17.v4 cv record.17.v5 cv wceq
  record.17.v4 cv record.17.v3 cv wcel record.17.v5 cv record.17.v3 cv wcel wi record.17.h2 record.17.v4 record.17.v5 record.17.v3 ax-13 ax-mp ax-mp record.17.v5 cv record.17.v2 cv
  wceq record.17.v5 cv record.17.v3 cv wcel record.17.v2 cv record.17.v3 cv wcel wi record.17.v4 cv record.17.v5 cv wceq record.17.v5 cv record.17.v2 cv wceq
  record.17.h2 record.17.h1 ax-mp record.17.v5 record.17.v2 record.17.v3 ax-13 ax-mp ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.18.v0 $f setvar v33v0 $.
record.18.v1 $f setvar v33v1 $.
record.18.v2 $f setvar v33v2 $.
record.18.v3 $f setvar v33v3 $.
record.18.v4 $f wff v33v4 $.
record.18.v5 $f setvar v33v5 $.
record.18.v6 $f setvar v33v6 $.
record.18.v7 $f setvar v33v7 $.
record.18.v8 $f setvar v33v8 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v7 v33v3 $.
$d v33v7 v33v2 $.
$d v33v6 v33v5 $.
$d v33v3 v33v2 $.
record.18.h0 $e |- v33v4 $.
record.18.h1 $e |- ( v33v4 -> ( ( v33v5 = v33v6 -> ( v33v7 e. v33v2 <-> v33v7 e. v33v3 ) ) -> ( v33v8 e. v33v5 <-> v33v8 e. v33v6 ) ) ) $.
record.18.h2 $e |- ( v33v5 = v33v6 -> ( v33v7 e. v33v2 <-> v33v7 e. v33v3 ) ) $.
record.18 $p |- A. v33v0 A. v33v1 v33v2 = v33v3 $=
  record.18.v2 cv record.18.v3 cv wceq record.18.v1 wal record.18.v0 record.18.v2 cv record.18.v3 cv wceq record.18.v1 record.18.v7 cv record.18.v2 cv wcel record.18.v7 cv record.18.v3
  cv wcel wb record.18.v7 wal record.18.v2 cv record.18.v3 cv wceq record.18.v7 cv record.18.v2 cv wcel record.18.v7 cv record.18.v3 cv wcel wb record.18.v7
  record.18.v5 cv record.18.v6 cv wceq record.18.v7 cv record.18.v2 cv wcel record.18.v7 cv record.18.v3 cv wcel wb record.18.v8 cv record.18.v5 cv wcel record.18.v8
  cv record.18.v6 cv wcel wb record.18.v8 wal record.18.v5 cv record.18.v6 cv wceq record.18.v8 cv record.18.v5 cv wcel record.18.v8 cv record.18.v6 cv wcel
  wb record.18.v8 record.18.v5 cv record.18.v6 cv wceq record.18.v7 cv record.18.v2 cv wcel record.18.v7 cv record.18.v3 cv wcel wb wi record.18.v8 cv record.18.v5
  cv wcel record.18.v8 cv record.18.v6 cv wcel wb record.18.h2 record.18.v4 record.18.v5 cv record.18.v6 cv wceq record.18.v7 cv record.18.v2 cv wcel record.18.v7 cv
  record.18.v3 cv wcel wb wi record.18.v8 cv record.18.v5 cv wcel record.18.v8 cv record.18.v6 cv wcel wb wi record.18.h0 record.18.h1 ax-mp ax-mp ax-gen
  record.18.v5 record.18.v6 record.18.v8 ax-ext ax-mp record.18.h2 ax-mp ax-gen record.18.v2 record.18.v3 record.18.v7 ax-ext ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.19.v0 $f setvar v33v0 $.
record.19.v1 $f setvar v33v1 $.
record.19.v2 $f setvar v33v2 $.
record.19.v3 $f setvar v33v3 $.
record.19.v4 $f class v33v4 $.
record.19.v5 $f class v33v5 $.
record.19.v6 $f setvar v33v6 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v1 v33v0 $.
record.19 $p |- A. v33v0 ( v33v0 = v33v1 -> A. v33v2 A. v33v3 ( v33v4 -i^i v33v5 ) = { v33v6 | ( v33v6 e. v33v4 -/\ v33v6 e. v33v5 ) } ) $=
  record.19.v0 cv record.19.v1 cv wceq record.19.v4 record.19.v5 cnin record.19.v6 cv record.19.v4 wcel record.19.v6 cv record.19.v5 wcel wnan record.19.v6 cab wceq record.19.v3 wal
  record.19.v2 wal wi record.19.v0 record.19.v4 record.19.v5 cnin record.19.v6 cv record.19.v4 wcel record.19.v6 cv record.19.v5 wcel wnan record.19.v6 cab wceq record.19.v3 wal record.19.v2
  wal record.19.v0 cv record.19.v1 cv wceq record.19.v4 record.19.v5 cnin record.19.v6 cv record.19.v4 wcel record.19.v6 cv record.19.v5 wcel wnan record.19.v6 cab wceq record.19.v3
  wal record.19.v2 wal wi record.19.v4 record.19.v5 cnin record.19.v6 cv record.19.v4 wcel record.19.v6 cv record.19.v5 wcel wnan record.19.v6 cab wceq record.19.v3 wal record.19.v2
  record.19.v4 record.19.v5 cnin record.19.v6 cv record.19.v4 wcel record.19.v6 cv record.19.v5 wcel wnan record.19.v6 cab wceq record.19.v3 record.19.v6 record.19.v4 record.19.v5 df-nin ax-gen ax-gen
  record.19.v4 record.19.v5 cnin record.19.v6 cv record.19.v4 wcel record.19.v6 cv record.19.v5 wcel wnan record.19.v6 cab wceq record.19.v3 wal record.19.v2 wal record.19.v0 cv record.19.v1
  cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.20.v0 $f wff v33v0 $.
record.20.v1 $f class v33v1 $.
record.20.v2 $f class v33v2 $.
record.20.v3 $f class v33v3 $.
record.20.v4 $f setvar v33v4 $.
record.20.v5 $f wff v33v5 $.
record.20.h0 $e |- ( ( v33v1 i^i v33v2 ) = ~ ( v33v1 -i^i v33v2 ) -> ( ( [. v33v3 / v33v4 ]. v33v5 <-> v33v3 e. { v33v4 | v33v5 } ) -> v33v0 ) ) $.
record.20 $p |- v33v0 $=
  record.20.v5 record.20.v4 record.20.v3 wsbc record.20.v3 record.20.v5 record.20.v4 cab wcel wb record.20.v0 record.20.v5 record.20.v4 record.20.v3 df-sbc record.20.v1 record.20.v2 cin record.20.v1 record.20.v2 cnin ccompl
  wceq record.20.v5 record.20.v4 record.20.v3 wsbc record.20.v3 record.20.v5 record.20.v4 cab wcel wb record.20.v0 wi record.20.v1 record.20.v2 df-in record.20.h0 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.21.v0 $f wff v33v0 $.
record.21.v1 $f wff v33v1 $.
record.21.v2 $f setvar v33v2 $.
record.21.v3 $f setvar v33v3 $.
record.21.v4 $f setvar v33v4 $.
record.21.v5 $f setvar v33v5 $.
record.21.v6 $f setvar v33v6 $.
record.21.v7 $f setvar v33v7 $.
record.21.h0 $e |- v33v1 $.
record.21.h1 $e |- ( v33v2 = v33v3 -> ( ( v33v2 = v33v4 -> v33v3 = v33v4 ) -> ( A. v33v5 A. v33v6 A. v33v7 3c = Nc { (/) , _V , ( _V \ { (/) } ) } -> ( v33v1 -> v33v0 ) ) ) ) $.
record.21.h2 $e |- v33v2 = v33v3 $.
record.21 $p |- v33v0 $=
  record.21.v1 record.21.v0 record.21.h0 c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.21.v7 wal record.21.v6 wal record.21.v5 wal record.21.v1 record.21.v0 wi
  c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.21.v7 wal record.21.v6 wal record.21.v5 c3c c0 cvv cvv c0 csn cdif
  ctp cnc wceq record.21.v7 wal record.21.v6 c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.21.v7 df-3c ax-gen ax-gen ax-gen record.21.v2
  cv record.21.v4 cv wceq record.21.v3 cv record.21.v4 cv wceq wi c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.21.v7 wal
  record.21.v6 wal record.21.v5 wal record.21.v1 record.21.v0 wi wi record.21.v2 cv record.21.v3 cv wceq record.21.v2 cv record.21.v4 cv wceq record.21.v3 cv record.21.v4 cv
  wceq wi record.21.h2 record.21.v2 record.21.v3 record.21.v4 ax-8 ax-mp record.21.v2 cv record.21.v3 cv wceq record.21.v2 cv record.21.v4 cv wceq record.21.v3 cv record.21.v4 cv
  wceq wi c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.21.v7 wal record.21.v6 wal record.21.v5 wal record.21.v1 record.21.v0 wi wi
  wi record.21.h2 record.21.h1 ax-mp ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.22.v0 $f setvar v33v0 $.
record.22.v1 $f setvar v33v1 $.
record.22.v2 $f setvar v33v2 $.
record.22.v3 $f setvar v33v3 $.
$d v33v2 v33v1 $.
$d v33v1 v33v0 $.
record.22.h0 $e |- A. v33v3 v33v2 = v33v1 $.
record.22 $p |- A. v33v0 A. v33v0 v33v1 = v33v2 $=
  record.22.v1 cv record.22.v2 cv wceq record.22.v0 wal record.22.v0 record.22.v1 cv record.22.v2 cv wceq record.22.v0 record.22.v1 cv record.22.v2 cv wceq record.22.v1 wal record.22.v1
  cv record.22.v2 cv wceq record.22.v2 cv record.22.v1 cv wceq record.22.v2 wal record.22.v1 cv record.22.v2 cv wceq record.22.v1 wal record.22.v2 cv record.22.v1 cv
  wceq record.22.v2 record.22.v2 cv record.22.v1 cv wceq record.22.v3 wal record.22.v2 cv record.22.v1 cv wceq record.22.h0 record.22.v2 cv record.22.v1 cv wceq record.22.v3 ax-4
  ax-mp ax-gen record.22.v2 record.22.v1 ax-10 ax-mp record.22.v1 cv record.22.v2 cv wceq record.22.v1 ax-4 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.23.v0 $f wff v33v0 $.
record.23.v1 $f setvar v33v1 $.
record.23.v2 $f setvar v33v2 $.
record.23.v3 $f setvar v33v3 $.
record.23.v4 $f wff v33v4 $.
record.23.v5 $f wff v33v5 $.
record.23.v6 $f wff v33v6 $.
record.23.v7 $f setvar v33v7 $.
record.23.v8 $f setvar v33v8 $.
record.23.v9 $f wff v33v9 $.
record.23.v10 $f wff v33v10 $.
record.23.v11 $f wff v33v11 $.
record.23.h0 $e |- ( A. v33v1 A. v33v2 A. v33v3 ( ( v33v4 -> ( v33v5 -> v33v6 ) ) -> ( ( v33v4 -> v33v5 ) -> ( v33v4 -> v33v6 ) ) ) -> ( A. v33v7 A. v33v8 ( ( v33v9 -> ( v33v10 -> v33v11 ) ) -> ( ( v33v9 -> v33v10 ) -> ( v33v9 -> v33v11 ) ) ) -> v33v0 ) ) $.
record.23 $p |- v33v0 $=
  record.23.v9 record.23.v10 record.23.v11 wi wi record.23.v9 record.23.v10 wi record.23.v9 record.23.v11 wi wi wi record.23.v8 wal record.23.v7 wal record.23.v0 record.23.v9 record.23.v10 record.23.v11 wi
  wi record.23.v9 record.23.v10 wi record.23.v9 record.23.v11 wi wi wi record.23.v8 wal record.23.v7 record.23.v9 record.23.v10 record.23.v11 wi wi record.23.v9 record.23.v10 wi record.23.v9 record.23.v11
  wi wi wi record.23.v8 record.23.v9 record.23.v10 record.23.v11 ax-2 ax-gen ax-gen record.23.v4 record.23.v5 record.23.v6 wi wi record.23.v4 record.23.v5 wi record.23.v4 record.23.v6 wi wi
  wi record.23.v3 wal record.23.v2 wal record.23.v1 wal record.23.v9 record.23.v10 record.23.v11 wi wi record.23.v9 record.23.v10 wi record.23.v9 record.23.v11 wi wi wi record.23.v8 wal
  record.23.v7 wal record.23.v0 wi record.23.v4 record.23.v5 record.23.v6 wi wi record.23.v4 record.23.v5 wi record.23.v4 record.23.v6 wi wi wi record.23.v3 wal record.23.v2 wal record.23.v1
  record.23.v4 record.23.v5 record.23.v6 wi wi record.23.v4 record.23.v5 wi record.23.v4 record.23.v6 wi wi wi record.23.v3 wal record.23.v2 record.23.v4 record.23.v5 record.23.v6 wi wi record.23.v4
  record.23.v5 wi record.23.v4 record.23.v6 wi wi wi record.23.v3 record.23.v4 record.23.v5 record.23.v6 ax-2 ax-gen ax-gen ax-gen record.23.h0 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.24.v0 $f wff v33v0 $.
record.24.v1 $f wff v33v1 $.
record.24.v2 $f wff v33v2 $.
record.24.v3 $f setvar v33v3 $.
record.24.v4 $f setvar v33v4 $.
record.24.v5 $f class v33v5 $.
record.24.v6 $f wff v33v6 $.
record.24.v7 $f setvar v33v7 $.
record.24.v8 $f setvar v33v8 $.
record.24.v9 $f class v33v9 $.
record.24.v10 $f wff v33v10 $.
record.24.h0 $e |- v33v1 $.
record.24.h1 $e |- v33v2 $.
record.24.h2 $e |- ( A. v33v3 ( A. v33v4 e. v33v5 v33v6 <-> A. v33v4 ( v33v4 e. v33v5 -> v33v6 ) ) -> ( v33v1 -> ( A. v33v7 ( A. v33v8 e. v33v9 v33v10 <-> A. v33v8 ( v33v8 e. v33v9 -> v33v10 ) ) -> ( v33v2 -> v33v0 ) ) ) ) $.
record.24 $p |- v33v0 $=
  record.24.v2 record.24.v0 record.24.h1 record.24.v10 record.24.v8 record.24.v9 wral record.24.v8 cv record.24.v9 wcel record.24.v10 wi record.24.v8 wal wb record.24.v7 wal record.24.v2 record.24.v0 wi record.24.v10
  record.24.v8 record.24.v9 wral record.24.v8 cv record.24.v9 wcel record.24.v10 wi record.24.v8 wal wb record.24.v7 record.24.v10 record.24.v8 record.24.v9 df-ral ax-gen record.24.v1 record.24.v10 record.24.v8 record.24.v9
  wral record.24.v8 cv record.24.v9 wcel record.24.v10 wi record.24.v8 wal wb record.24.v7 wal record.24.v2 record.24.v0 wi wi record.24.h0 record.24.v6 record.24.v4 record.24.v5 wral record.24.v4
  cv record.24.v5 wcel record.24.v6 wi record.24.v4 wal wb record.24.v3 wal record.24.v1 record.24.v10 record.24.v8 record.24.v9 wral record.24.v8 cv record.24.v9 wcel record.24.v10 wi record.24.v8
  wal wb record.24.v7 wal record.24.v2 record.24.v0 wi wi wi record.24.v6 record.24.v4 record.24.v5 wral record.24.v4 cv record.24.v5 wcel record.24.v6 wi record.24.v4 wal wb
  record.24.v3 record.24.v6 record.24.v4 record.24.v5 df-ral ax-gen record.24.h2 ax-mp ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 $.
record.25.v0 $f wff v33v0 $.
record.25.v1 $f setvar v33v1 $.
record.25.v2 $f setvar v33v2 $.
record.25.v3 $f setvar v33v3 $.
record.25.v4 $f setvar v33v4 $.
record.25.v5 $f setvar v33v5 $.
record.25.v6 $f setvar v33v6 $.
record.25.v7 $f setvar v33v7 $.
record.25.v8 $f setvar v33v8 $.
record.25.h0 $e |- ( A. v33v1 ( ( v33v2 = v33v3 -> v33v4 e. v33v2 ) -> ( v33v2 = v33v3 -> v33v4 e. v33v3 ) ) -> ( A. v33v5 ( v33v6 = v33v7 -> ( v33v6 = v33v8 -> v33v7 = v33v8 ) ) -> v33v0 ) ) $.
record.25 $p |- v33v0 $=
  record.25.v6 cv record.25.v7 cv wceq record.25.v6 cv record.25.v8 cv wceq record.25.v7 cv record.25.v8 cv wceq wi wi record.25.v5 wal record.25.v0 record.25.v6 cv
  record.25.v7 cv wceq record.25.v6 cv record.25.v8 cv wceq record.25.v7 cv record.25.v8 cv wceq wi wi record.25.v5 record.25.v6 record.25.v7 record.25.v8 ax-8 ax-gen record.25.v2
  cv record.25.v3 cv wceq record.25.v4 cv record.25.v2 cv wcel wi record.25.v2 cv record.25.v3 cv wceq record.25.v4 cv record.25.v3 cv wcel wi wi
  record.25.v1 wal record.25.v6 cv record.25.v7 cv wceq record.25.v6 cv record.25.v8 cv wceq record.25.v7 cv record.25.v8 cv wceq wi wi record.25.v5 wal record.25.v0
  wi record.25.v2 cv record.25.v3 cv wceq record.25.v4 cv record.25.v2 cv wcel wi record.25.v2 cv record.25.v3 cv wceq record.25.v4 cv record.25.v3 cv wcel
  wi wi record.25.v1 record.25.v2 cv record.25.v3 cv wceq record.25.v4 cv record.25.v2 cv wcel record.25.v4 cv record.25.v3 cv wcel wi wi record.25.v2 cv
  record.25.v3 cv wceq record.25.v4 cv record.25.v2 cv wcel wi record.25.v2 cv record.25.v3 cv wceq record.25.v4 cv record.25.v3 cv wcel wi wi record.25.v2
  record.25.v3 record.25.v4 ax-14 record.25.v2 cv record.25.v3 cv wceq record.25.v4 cv record.25.v2 cv wcel record.25.v4 cv record.25.v3 cv wcel ax-2 ax-mp ax-gen record.25.h0
  ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.26.v0 $f setvar v33v0 $.
record.26.v1 $f setvar v33v1 $.
record.26.v2 $f setvar v33v2 $.
record.26.v3 $f setvar v33v3 $.
record.26.v4 $f setvar v33v4 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.26.h0 $e |- ( v33v3 = v33v4 -> v33v2 = v33v1 ) $.
record.26.h1 $e |- v33v4 = v33v3 $.
record.26 $p |- A. v33v0 A. v33v1 v33v1 = v33v2 $=
  record.26.v1 cv record.26.v2 cv wceq record.26.v1 wal record.26.v0 record.26.v1 cv record.26.v2 cv wceq record.26.v1 record.26.v1 cv record.26.v2 cv wceq record.26.v1 wal record.26.v1
  cv record.26.v2 cv wceq record.26.v2 cv record.26.v1 cv wceq record.26.v2 wal record.26.v1 cv record.26.v2 cv wceq record.26.v1 wal record.26.v2 cv record.26.v1 cv
  wceq record.26.v2 record.26.v3 cv record.26.v4 cv wceq record.26.v2 cv record.26.v1 cv wceq record.26.v3 cv record.26.v4 cv wceq record.26.v3 wal record.26.v3 cv record.26.v4
  cv wceq record.26.v4 cv record.26.v3 cv wceq record.26.v4 wal record.26.v3 cv record.26.v4 cv wceq record.26.v3 wal record.26.v4 cv record.26.v3 cv wceq record.26.v4
  record.26.h1 ax-gen record.26.v4 record.26.v3 ax-10 ax-mp record.26.v3 cv record.26.v4 cv wceq record.26.v3 ax-4 ax-mp record.26.h0 ax-mp ax-gen record.26.v2 record.26.v1 ax-10 ax-mp record.26.v1
  cv record.26.v2 cv wceq record.26.v1 ax-4 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.27.v0 $f wff v33v0 $.
record.27.v1 $f wff v33v1 $.
record.27.v2 $f class v33v2 $.
record.27.v3 $f class v33v3 $.
record.27.v4 $f setvar v33v4 $.
record.27.v5 $f setvar v33v5 $.
record.27.v6 $f setvar v33v6 $.
record.27.v7 $f class v33v7 $.
record.27.v8 $f class v33v8 $.
record.27.v9 $f setvar v33v9 $.
record.27.v10 $f setvar v33v10 $.
record.27.v11 $f setvar v33v11 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v9 v33v6 $.
$d v33v4 v33v3 $.
$d v33v4 v33v2 $.
$d v33v4 v33v10 $.
$d v33v4 v33v11 $.
$d v33v10 v33v11 $.
record.27.h0 $e |- v33v1 $.
record.27.h1 $e |- ( ( v33v2 = v33v3 <-> A. v33v4 ( v33v4 e. v33v2 <-> v33v4 e. v33v3 ) ) -> ( A. v33v5 ( v33v6 e. v33v7 |-> v33v8 ) = { <. v33v6 , v33v9 >. | ( v33v6 e. v33v7 /\ v33v9 = v33v8 ) } -> ( v33v1 -> v33v0 ) ) ) $.
record.27 $p |- v33v0 $=
  record.27.v1 record.27.v0 record.27.h0 record.27.v6 record.27.v7 record.27.v8 cmpt record.27.v6 cv record.27.v7 wcel record.27.v9 cv record.27.v8 wceq wa record.27.v6 record.27.v9 copab wceq record.27.v5 wal
  record.27.v1 record.27.v0 wi record.27.v6 record.27.v7 record.27.v8 cmpt record.27.v6 cv record.27.v7 wcel record.27.v9 cv record.27.v8 wceq wa record.27.v6 record.27.v9 copab wceq record.27.v5 record.27.v6
  record.27.v9 record.27.v7 record.27.v8 df-mpt ax-gen record.27.v2 record.27.v3 wceq record.27.v4 cv record.27.v2 wcel record.27.v4 cv record.27.v3 wcel wb record.27.v4 wal wb record.27.v6 record.27.v7
  record.27.v8 cmpt record.27.v6 cv record.27.v7 wcel record.27.v9 cv record.27.v8 wceq wa record.27.v6 record.27.v9 copab wceq record.27.v5 wal record.27.v1 record.27.v0 wi wi record.27.v4
  record.27.v10 record.27.v11 record.27.v2 record.27.v3 record.27.v10 record.27.v11 record.27.v4 ax-ext df-cleq record.27.h1 ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.28.v0 $f setvar v33v0 $.
record.28.v1 $f wff v33v1 $.
record.28.v2 $f class v33v2 $.
record.28.v3 $f class v33v3 $.
record.28.v4 $f setvar v33v4 $.
record.28.v5 $f setvar v33v5 $.
record.28.v6 $f setvar v33v6 $.
record.28.v7 $f setvar v33v7 $.
record.28.h0 $e |- ( ( v33v2 C_ v33v3 <-> ( v33v2 i^i v33v3 ) = v33v2 ) -> -. A. v33v4 v33v4 = v33v5 ) $.
record.28.h1 $e |- ( A. v33v6 ( -. A. v33v4 v33v4 = v33v7 -> ( v33v5 = v33v7 -> A. v33v4 v33v5 = v33v7 ) ) -> v33v1 ) $.
record.28 $p |- A. v33v0 v33v1 $=
  record.28.v1 record.28.v0 record.28.v4 cv record.28.v7 cv wceq record.28.v4 wal wn record.28.v5 cv record.28.v7 cv wceq record.28.v5 cv record.28.v7 cv wceq record.28.v4 wal
  wi wi record.28.v6 wal record.28.v1 record.28.v4 cv record.28.v7 cv wceq record.28.v4 wal wn record.28.v5 cv record.28.v7 cv wceq record.28.v5 cv record.28.v7 cv
  wceq record.28.v4 wal wi wi record.28.v6 record.28.v4 cv record.28.v5 cv wceq record.28.v4 wal wn record.28.v4 cv record.28.v7 cv wceq record.28.v4 wal wn
  record.28.v5 cv record.28.v7 cv wceq record.28.v5 cv record.28.v7 cv wceq record.28.v4 wal wi wi record.28.v2 record.28.v3 wss record.28.v2 record.28.v3 cin record.28.v2 wceq
  wb record.28.v4 cv record.28.v5 cv wceq record.28.v4 wal wn record.28.v2 record.28.v3 df-ss record.28.h0 ax-mp record.28.v5 record.28.v7 record.28.v4 ax-12o ax-mp ax-gen record.28.h1 ax-mp
  ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.29.v0 $f setvar v33v0 $.
record.29.v1 $f setvar v33v1 $.
record.29.v2 $f setvar v33v2 $.
record.29.v3 $f setvar v33v3 $.
record.29.v4 $f setvar v33v4 $.
record.29.v5 $f class v33v5 $.
$d v33v5 v33v3 $.
record.29 $p |- A. v33v0 A. v33v1 A. v33v2 ( v33v0 = v33v3 -> A. v33v4 ~P1 v33v5 = ( ~P v33v5 i^i 1c ) ) $=
  record.29.v0 cv record.29.v3 cv wceq record.29.v5 cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 wal wi record.29.v2 wal record.29.v1 wal record.29.v0 record.29.v0 cv
  record.29.v3 cv wceq record.29.v5 cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 wal wi record.29.v2 wal record.29.v1 record.29.v0 cv record.29.v3 cv wceq record.29.v5
  cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 wal wi record.29.v2 record.29.v5 cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 wal record.29.v0 cv record.29.v3
  cv wceq record.29.v5 cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 wal wi record.29.v5 cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 record.29.v5 df-pw1
  ax-gen record.29.v5 cpw1 record.29.v5 cpw c1c cin wceq record.29.v4 wal record.29.v0 cv record.29.v3 cv wceq ax-1 ax-mp ax-gen ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.30.v0 $f setvar v33v0 $.
record.30.v1 $f setvar v33v1 $.
record.30.v2 $f setvar v33v2 $.
record.30.v3 $f wff v33v3 $.
record.30.v4 $f setvar v33v4 $.
record.30.v5 $f class v33v5 $.
record.30.v6 $f setvar v33v6 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
record.30.h0 $e |- ( A. v33v4 ~P v33v5 = { v33v6 | v33v6 C_ v33v5 } -> ( 3c = Nc { (/) , _V , ( _V \ { (/) } ) } -> v33v3 ) ) $.
record.30 $p |- A. v33v0 A. v33v1 ( v33v1 = v33v2 -> v33v3 ) $=
  record.30.v1 cv record.30.v2 cv wceq record.30.v3 wi record.30.v1 wal record.30.v0 record.30.v1 cv record.30.v2 cv wceq record.30.v3 wi record.30.v1 record.30.v3 record.30.v1 cv record.30.v2
  cv wceq record.30.v3 wi c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.30.v3 df-3c record.30.v5 cpw record.30.v6 cv record.30.v5 wss
  record.30.v6 cab wceq record.30.v4 wal c3c c0 cvv cvv c0 csn cdif ctp cnc wceq record.30.v3 wi record.30.v5 cpw record.30.v6 cv record.30.v5
  wss record.30.v6 cab wceq record.30.v4 record.30.v6 record.30.v5 df-pw ax-gen record.30.h0 ax-mp ax-mp record.30.v3 record.30.v1 cv record.30.v2 cv wceq ax-1 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.31.v0 $f wff v33v0 $.
record.31.v1 $f setvar v33v1 $.
record.31.v2 $f setvar v33v2 $.
record.31.v3 $f class v33v3 $.
record.31.v4 $f class v33v4 $.
record.31.v5 $f setvar v33v5 $.
record.31.v6 $f class v33v6 $.
record.31.v7 $f class v33v7 $.
record.31.v8 $f setvar v33v8 $.
record.31.v9 $f setvar v33v9 $.
record.31.v10 $f setvar v33v10 $.
$d v33v8 v33v7 $.
$d v33v8 v33v6 $.
$d v33v8 v33v9 $.
$d v33v8 v33v10 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v2 $.
$d v33v9 v33v10 $.
record.31.h0 $e |- ( A. v33v1 ( v33v2 e. v33v3 |-> v33v4 ) = { <. v33v2 , v33v5 >. | ( v33v2 e. v33v3 /\ v33v5 = v33v4 ) } -> ( ( v33v6 = v33v7 <-> A. v33v8 ( v33v8 e. v33v6 <-> v33v8 e. v33v7 ) ) -> v33v0 ) ) $.
record.31 $p |- v33v0 $=
  record.31.v6 record.31.v7 wceq record.31.v8 cv record.31.v6 wcel record.31.v8 cv record.31.v7 wcel wb record.31.v8 wal wb record.31.v0 record.31.v8 record.31.v9 record.31.v10 record.31.v6 record.31.v7 record.31.v9
  record.31.v10 record.31.v8 ax-ext df-cleq record.31.v2 record.31.v3 record.31.v4 cmpt record.31.v2 cv record.31.v3 wcel record.31.v5 cv record.31.v4 wceq wa record.31.v2 record.31.v5 copab wceq record.31.v1
  wal record.31.v6 record.31.v7 wceq record.31.v8 cv record.31.v6 wcel record.31.v8 cv record.31.v7 wcel wb record.31.v8 wal wb record.31.v0 wi record.31.v2 record.31.v3 record.31.v4 cmpt
  record.31.v2 cv record.31.v3 wcel record.31.v5 cv record.31.v4 wceq wa record.31.v2 record.31.v5 copab wceq record.31.v1 record.31.v2 record.31.v5 record.31.v3 record.31.v4 df-mpt ax-gen record.31.h0 ax-mp
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.32.v0 $f setvar v33v0 $.
record.32.v1 $f setvar v33v1 $.
record.32.v2 $f setvar v33v2 $.
record.32.v3 $f class v33v3 $.
$d v33v1 v33v0 $.
record.32 $p |- A. v33v0 ( v33v0 = v33v1 -> A. v33v2 SI_3 v33v3 = ( ( SI 1st (x) ( SI ( 1st o. 2nd ) (x) SI ( 2nd o. 2nd ) ) ) " ~P1 v33v3 ) ) $=
  record.32.v0 cv record.32.v1 cv wceq record.32.v3 csi3 c1st csi c1st c2nd ccom csi c2nd c2nd ccom csi ctxp ctxp record.32.v3 cpw1 cima
  wceq record.32.v2 wal wi record.32.v0 record.32.v3 csi3 c1st csi c1st c2nd ccom csi c2nd c2nd ccom csi ctxp ctxp record.32.v3 cpw1 cima
  wceq record.32.v2 wal record.32.v0 cv record.32.v1 cv wceq record.32.v3 csi3 c1st csi c1st c2nd ccom csi c2nd c2nd ccom csi ctxp ctxp
  record.32.v3 cpw1 cima wceq record.32.v2 wal wi record.32.v3 csi3 c1st csi c1st c2nd ccom csi c2nd c2nd ccom csi ctxp ctxp record.32.v3
  cpw1 cima wceq record.32.v2 record.32.v3 df-si3 ax-gen record.32.v3 csi3 c1st csi c1st c2nd ccom csi c2nd c2nd ccom csi ctxp ctxp record.32.v3
  cpw1 cima wceq record.32.v2 wal record.32.v0 cv record.32.v1 cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.33.v0 $f setvar v33v0 $.
record.33.v1 $f setvar v33v1 $.
record.33.v2 $f setvar v33v2 $.
record.33.v3 $f setvar v33v3 $.
record.33.v4 $f setvar v33v4 $.
record.33.v5 $f setvar v33v5 $.
record.33.v6 $f wff v33v6 $.
record.33.v7 $f wff v33v7 $.
$d v33v5 v33v2 $.
$d v33v5 v33v1 $.
$d v33v4 v33v3 $.
$d v33v2 v33v1 $.
record.33.h0 $e |- v33v7 $.
record.33.h1 $e |- ( v33v7 -> ( Compose = ( v33v3 e. _V , v33v4 e. _V |-> ( v33v3 o. v33v4 ) ) -> A. v33v5 ( v33v6 <-> v33v5 e. v33v2 ) ) ) $.
record.33 $p |- A. v33v0 A. v33v1 ( v33v1 = v33v2 -> ( Compose = ( v33v3 e. _V , v33v4 e. _V |-> ( v33v3 o. v33v4 ) ) -> A. v33v5 ( v33v6 <-> v33v5 e. v33v2 ) ) ) $=
  record.33.v1 cv record.33.v2 cv wceq ccompose record.33.v3 record.33.v4 cvv cvv record.33.v3 cv record.33.v4 cv ccom cmpt2 wceq record.33.v6 record.33.v5 cv record.33.v2 cv
  wcel wb record.33.v5 wal wi wi record.33.v1 wal record.33.v0 record.33.v1 cv record.33.v2 cv wceq ccompose record.33.v3 record.33.v4 cvv cvv record.33.v3 cv record.33.v4
  cv ccom cmpt2 wceq record.33.v6 record.33.v5 cv record.33.v2 cv wcel wb record.33.v5 wal wi wi record.33.v1 ccompose record.33.v3 record.33.v4 cvv cvv record.33.v3
  cv record.33.v4 cv ccom cmpt2 wceq record.33.v6 record.33.v5 cv record.33.v2 cv wcel wb record.33.v5 wal wi record.33.v1 cv record.33.v2 cv wceq ccompose
  record.33.v3 record.33.v4 cvv cvv record.33.v3 cv record.33.v4 cv ccom cmpt2 wceq record.33.v6 record.33.v5 cv record.33.v2 cv wcel wb record.33.v5 wal wi wi
  record.33.v7 ccompose record.33.v3 record.33.v4 cvv cvv record.33.v3 cv record.33.v4 cv ccom cmpt2 wceq record.33.v6 record.33.v5 cv record.33.v2 cv wcel wb record.33.v5 wal
  wi record.33.h0 record.33.h1 ax-mp ccompose record.33.v3 record.33.v4 cvv cvv record.33.v3 cv record.33.v4 cv ccom cmpt2 wceq record.33.v6 record.33.v5 cv record.33.v2 cv wcel
  wb record.33.v5 wal wi record.33.v1 cv record.33.v2 cv wceq ax-1 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.34.v0 $f setvar v33v0 $.
record.34.v1 $f setvar v33v1 $.
record.34.v2 $f setvar v33v2 $.
record.34.v3 $f setvar v33v3 $.
record.34.v4 $f setvar v33v4 $.
record.34.v5 $f wff v33v5 $.
record.34.v6 $f setvar v33v6 $.
record.34.v7 $f setvar v33v7 $.
$d v33v7 v33v1 $.
$d v33v7 v33v0 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v6 v33v3 $.
$d v33v6 v33v2 $.
$d v33v1 v33v0 $.
record.34.h0 $e |- ( { <. <. v33v2 , v33v3 >. , v33v4 >. | v33v5 } = { v33v6 | E. v33v2 E. v33v3 E. v33v4 ( v33v6 = <. <. v33v2 , v33v3 >. , v33v4 >. /\ v33v5 ) } -> ( v33v7 e. v33v1 <-> v33v7 e. v33v0 ) ) $.
record.34 $p |- A. v33v0 v33v0 = v33v1 $=
  record.34.v1 cv record.34.v0 cv wceq record.34.v1 wal record.34.v0 cv record.34.v1 cv wceq record.34.v0 wal record.34.v1 cv record.34.v0 cv wceq record.34.v1 record.34.v7 cv
  record.34.v1 cv wcel record.34.v7 cv record.34.v0 cv wcel wb record.34.v7 wal record.34.v1 cv record.34.v0 cv wceq record.34.v7 cv record.34.v1 cv wcel record.34.v7
  cv record.34.v0 cv wcel wb record.34.v7 record.34.v5 record.34.v2 record.34.v3 record.34.v4 coprab record.34.v6 cv record.34.v2 cv record.34.v3 cv cop record.34.v4 cv cop wceq
  record.34.v5 wa record.34.v4 wex record.34.v3 wex record.34.v2 wex record.34.v6 cab wceq record.34.v7 cv record.34.v1 cv wcel record.34.v7 cv record.34.v0 cv wcel wb
  record.34.v5 record.34.v2 record.34.v3 record.34.v4 record.34.v6 df-oprab record.34.h0 ax-mp ax-gen record.34.v1 record.34.v0 record.34.v7 ax-ext ax-mp ax-gen record.34.v1 record.34.v0 ax-10 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.35.v0 $f wff v33v0 $.
record.35.v1 $f setvar v33v1 $.
record.35.v2 $f class v33v2 $.
record.35.v3 $f wff v33v3 $.
record.35.v4 $f setvar v33v4 $.
record.35.v5 $f class v33v5 $.
record.35.v6 $f class v33v6 $.
record.35.v7 $f setvar v33v7 $.
record.35.v8 $f setvar v33v8 $.
record.35.v9 $f setvar v33v9 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v8 $.
$d v33v7 v33v9 $.
$d v33v8 v33v9 $.
record.35.h0 $e |- ( ( E* v33v1 e. v33v2 v33v3 <-> E* v33v1 ( v33v1 e. v33v2 /\ v33v3 ) ) -> ( A. v33v4 ( v33v5 = v33v6 <-> A. v33v7 ( v33v7 e. v33v5 <-> v33v7 e. v33v6 ) ) -> v33v0 ) ) $.
record.35 $p |- v33v0 $=
  record.35.v5 record.35.v6 wceq record.35.v7 cv record.35.v5 wcel record.35.v7 cv record.35.v6 wcel wb record.35.v7 wal wb record.35.v4 wal record.35.v0 record.35.v5 record.35.v6 wceq record.35.v7
  cv record.35.v5 wcel record.35.v7 cv record.35.v6 wcel wb record.35.v7 wal wb record.35.v4 record.35.v7 record.35.v8 record.35.v9 record.35.v5 record.35.v6 record.35.v8 record.35.v9 record.35.v7 ax-ext df-cleq
  ax-gen record.35.v3 record.35.v1 record.35.v2 wrmo record.35.v1 cv record.35.v2 wcel record.35.v3 wa record.35.v1 wmo wb record.35.v5 record.35.v6 wceq record.35.v7 cv record.35.v5 wcel record.35.v7
  cv record.35.v6 wcel wb record.35.v7 wal wb record.35.v4 wal record.35.v0 wi record.35.v3 record.35.v1 record.35.v2 df-rmo record.35.h0 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.36.v0 $f setvar v33v0 $.
record.36.v1 $f wff v33v1 $.
record.36.v2 $f setvar v33v2 $.
record.36.v3 $f class v33v3 $.
record.36.v4 $f class v33v4 $.
record.36.v5 $f class v33v5 $.
record.36.v6 $f setvar v33v6 $.
record.36.h0 $e |- ( { v33v3 , v33v4 , v33v5 } = ( { v33v3 , v33v4 } u. { v33v5 } ) -> A. v33v6 v33v0 = v33v2 ) $.
record.36 $p |- ( A. v33v0 v33v1 -> A. v33v2 v33v1 ) $=
  record.36.v0 cv record.36.v2 cv wceq record.36.v0 wal record.36.v1 record.36.v0 wal record.36.v1 record.36.v2 wal wi record.36.v0 cv record.36.v2 cv wceq record.36.v0 record.36.v0 cv
  record.36.v2 cv wceq record.36.v6 wal record.36.v0 cv record.36.v2 cv wceq record.36.v3 record.36.v4 record.36.v5 ctp record.36.v3 record.36.v4 cpr record.36.v5 csn cun wceq record.36.v0
  cv record.36.v2 cv wceq record.36.v6 wal record.36.v3 record.36.v4 record.36.v5 df-tp record.36.h0 ax-mp record.36.v0 cv record.36.v2 cv wceq record.36.v6 ax-4 ax-mp ax-gen record.36.v1
  record.36.v0 record.36.v2 ax-10o ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.37.v0 $f setvar v33v0 $.
record.37.v1 $f wff v33v1 $.
record.37.v2 $f setvar v33v2 $.
record.37.v3 $f wff v33v3 $.
record.37.v4 $f wff v33v4 $.
record.37.v5 $f wff v33v5 $.
$d v33v2 v33v0 $.
record.37.h0 $e |- ( v33v3 -> v33v2 = v33v0 ) $.
record.37.h1 $e |- ( ( v33v4 -> ( v33v5 -> v33v4 ) ) -> v33v3 ) $.
record.37 $p |- ( A. v33v0 v33v1 -> v33v2 = v33v0 ) $=
  record.37.v2 cv record.37.v0 cv wceq record.37.v1 record.37.v0 wal record.37.v2 cv record.37.v0 cv wceq wi record.37.v3 record.37.v2 cv record.37.v0 cv wceq record.37.v4 record.37.v5
  record.37.v4 wi wi record.37.v3 record.37.v4 record.37.v5 ax-1 record.37.h1 ax-mp record.37.h0 ax-mp record.37.v2 cv record.37.v0 cv wceq record.37.v1 record.37.v0 wal ax-1 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.38.v0 $f setvar v33v0 $.
record.38.v1 $f setvar v33v1 $.
record.38.v2 $f wff v33v2 $.
record.38.v3 $f class v33v3 $.
record.38.v4 $f class v33v4 $.
$d v33v1 v33v0 $.
record.38 $p |- A. v33v0 ( v33v0 = v33v1 -> ( v33v2 -> [ v33v3 ] v33v4 = ( v33v4 " { v33v3 } ) ) ) $=
  record.38.v0 cv record.38.v1 cv wceq record.38.v2 record.38.v3 record.38.v4 cec record.38.v4 record.38.v3 csn cima wceq wi wi record.38.v0 record.38.v2 record.38.v3 record.38.v4 cec record.38.v4
  record.38.v3 csn cima wceq wi record.38.v0 cv record.38.v1 cv wceq record.38.v2 record.38.v3 record.38.v4 cec record.38.v4 record.38.v3 csn cima wceq wi wi record.38.v3
  record.38.v4 cec record.38.v4 record.38.v3 csn cima wceq record.38.v2 record.38.v3 record.38.v4 cec record.38.v4 record.38.v3 csn cima wceq wi record.38.v3 record.38.v4 df-ec record.38.v3 record.38.v4
  cec record.38.v4 record.38.v3 csn cima wceq record.38.v2 ax-1 ax-mp record.38.v2 record.38.v3 record.38.v4 cec record.38.v4 record.38.v3 csn cima wceq wi record.38.v0 cv record.38.v1
  cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.39.v0 $f setvar v33v0 $.
record.39.v1 $f setvar v33v1 $.
record.39.v2 $f setvar v33v2 $.
record.39.v3 $f setvar v33v3 $.
$d v33v3 v33v2 $.
$d v33v1 v33v0 $.
record.39 $p |- A. v33v0 ( v33v0 = v33v1 -> A. v33v1 ( v33v1 = v33v0 -> Cup = ( v33v2 e. _V , v33v3 e. _V |-> ( v33v2 u. v33v3 ) ) ) ) $=
  record.39.v0 cv record.39.v1 cv wceq record.39.v1 cv record.39.v0 cv wceq ccup record.39.v2 record.39.v3 cvv cvv record.39.v2 cv record.39.v3 cv cun cmpt2 wceq
  wi record.39.v1 wal wi record.39.v0 record.39.v1 cv record.39.v0 cv wceq ccup record.39.v2 record.39.v3 cvv cvv record.39.v2 cv record.39.v3 cv cun cmpt2 wceq
  wi record.39.v1 wal record.39.v0 cv record.39.v1 cv wceq record.39.v1 cv record.39.v0 cv wceq ccup record.39.v2 record.39.v3 cvv cvv record.39.v2 cv record.39.v3 cv
  cun cmpt2 wceq wi record.39.v1 wal wi record.39.v1 cv record.39.v0 cv wceq ccup record.39.v2 record.39.v3 cvv cvv record.39.v2 cv record.39.v3 cv cun
  cmpt2 wceq wi record.39.v1 ccup record.39.v2 record.39.v3 cvv cvv record.39.v2 cv record.39.v3 cv cun cmpt2 wceq record.39.v1 cv record.39.v0 cv wceq ccup
  record.39.v2 record.39.v3 cvv cvv record.39.v2 cv record.39.v3 cv cun cmpt2 wceq wi record.39.v2 record.39.v3 df-cup ccup record.39.v2 record.39.v3 cvv cvv record.39.v2 cv
  record.39.v3 cv cun cmpt2 wceq record.39.v1 cv record.39.v0 cv wceq ax-1 ax-mp ax-gen record.39.v1 cv record.39.v0 cv wceq ccup record.39.v2 record.39.v3 cvv
  cvv record.39.v2 cv record.39.v3 cv cun cmpt2 wceq wi record.39.v1 wal record.39.v0 cv record.39.v1 cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.40.v0 $f setvar v33v0 $.
record.40.v1 $f setvar v33v1 $.
record.40.v2 $f setvar v33v2 $.
record.40.v3 $f setvar v33v3 $.
record.40.v4 $f setvar v33v4 $.
record.40.v5 $f setvar v33v5 $.
record.40.v6 $f setvar v33v6 $.
record.40.v7 $f class v33v7 $.
record.40.v8 $f class v33v8 $.
record.40.v9 $f setvar v33v9 $.
$d v33v9 v33v8 $.
$d v33v9 v33v7 $.
$d v33v5 v33v2 $.
record.40.h0 $e |- ( A. v33v6 FRec ( v33v7 , v33v8 ) = Clos1 ( { <. 0c , v33v8 >. } , PProd ( ( v33v9 e. _V |-> ( v33v9 +c 1c ) ) , v33v7 ) ) -> A. v33v5 v33v5 = v33v2 ) $.
record.40 $p |- A. v33v0 A. v33v1 A. v33v2 A. v33v3 A. v33v4 v33v2 = v33v5 $=
  record.40.v2 cv record.40.v5 cv wceq record.40.v4 wal record.40.v3 wal record.40.v2 wal record.40.v1 wal record.40.v0 record.40.v2 cv record.40.v5 cv wceq record.40.v4 wal record.40.v3
  wal record.40.v2 wal record.40.v1 record.40.v2 cv record.40.v5 cv wceq record.40.v4 wal record.40.v3 wal record.40.v2 record.40.v2 cv record.40.v5 cv wceq record.40.v4 wal record.40.v3
  record.40.v2 cv record.40.v5 cv wceq record.40.v4 record.40.v2 cv record.40.v5 cv wceq record.40.v2 wal record.40.v2 cv record.40.v5 cv wceq record.40.v5 cv record.40.v2 cv
  wceq record.40.v5 wal record.40.v2 cv record.40.v5 cv wceq record.40.v2 wal record.40.v5 cv record.40.v2 cv wceq record.40.v5 record.40.v5 cv record.40.v2 cv wceq record.40.v5
  wal record.40.v5 cv record.40.v2 cv wceq record.40.v7 record.40.v8 cfrec c0c record.40.v8 cop csn record.40.v9 cvv record.40.v9 cv c1c cplc cmpt record.40.v7 cpprod
  cclos1 wceq record.40.v6 wal record.40.v5 cv record.40.v2 cv wceq record.40.v5 wal record.40.v7 record.40.v8 cfrec c0c record.40.v8 cop csn record.40.v9 cvv record.40.v9 cv
  c1c cplc cmpt record.40.v7 cpprod cclos1 wceq record.40.v6 record.40.v9 record.40.v7 record.40.v8 df-frec ax-gen record.40.h0 ax-mp record.40.v5 cv record.40.v2 cv wceq record.40.v5 ax-4
  ax-mp ax-gen record.40.v5 record.40.v2 ax-10 ax-mp record.40.v2 cv record.40.v5 cv wceq record.40.v2 ax-4 ax-mp ax-gen ax-gen ax-gen ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.41.v0 $f setvar v33v0 $.
record.41.v1 $f wff v33v1 $.
record.41.v2 $f wff v33v2 $.
record.41.v3 $f wff v33v3 $.
record.41.v4 $f class v33v4 $.
record.41.h0 $e |- ( v33v2 -> ( v33v3 -> v33v1 ) ) $.
record.41.h1 $e |- ( Ins3 v33v4 = ( v33v4 (x) _V ) -> v33v2 ) $.
record.41.h2 $e |- A. v33v0 v33v3 $.
record.41 $p |- A. v33v0 v33v1 $=
  record.41.v3 record.41.v0 wal record.41.v1 record.41.v0 wal record.41.h2 record.41.v3 record.41.v1 wi record.41.v0 wal record.41.v3 record.41.v0 wal record.41.v1 record.41.v0 wal wi record.41.v3 record.41.v1 wi
  record.41.v0 record.41.v2 record.41.v3 record.41.v1 wi record.41.v4 cins3 record.41.v4 cvv ctxp wceq record.41.v2 record.41.v4 df-ins3 record.41.h1 ax-mp record.41.h0 ax-mp ax-gen record.41.v3 record.41.v1 record.41.v0
  ax-5 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.42.v0 $f setvar v33v0 $.
record.42.v1 $f setvar v33v1 $.
record.42.v2 $f setvar v33v2 $.
record.42.v3 $f setvar v33v3 $.
record.42.v4 $f setvar v33v4 $.
$d v33v4 v33v3 $.
$d v33v2 v33v1 $.
record.42 $p |- A. v33v0 A. v33v1 ( v33v1 = v33v2 -> Odd[fin] = { v33v3 | ( E. v33v4 e. Nn v33v3 = ( ( v33v4 +c v33v4 ) +c 1c ) /\ v33v3 =/= (/) ) } ) $=
  record.42.v1 cv record.42.v2 cv wceq coddfin record.42.v3 cv record.42.v4 cv record.42.v4 cv cplc c1c cplc wceq record.42.v4 cnnc wrex record.42.v3 cv c0
  wne wa record.42.v3 cab wceq wi record.42.v1 wal record.42.v0 record.42.v1 cv record.42.v2 cv wceq coddfin record.42.v3 cv record.42.v4 cv record.42.v4 cv cplc
  c1c cplc wceq record.42.v4 cnnc wrex record.42.v3 cv c0 wne wa record.42.v3 cab wceq wi record.42.v1 coddfin record.42.v3 cv record.42.v4 cv record.42.v4
  cv cplc c1c cplc wceq record.42.v4 cnnc wrex record.42.v3 cv c0 wne wa record.42.v3 cab wceq record.42.v1 cv record.42.v2 cv wceq coddfin
  record.42.v3 cv record.42.v4 cv record.42.v4 cv cplc c1c cplc wceq record.42.v4 cnnc wrex record.42.v3 cv c0 wne wa record.42.v3 cab wceq wi
  record.42.v3 record.42.v4 df-oddfin coddfin record.42.v3 cv record.42.v4 cv record.42.v4 cv cplc c1c cplc wceq record.42.v4 cnnc wrex record.42.v3 cv c0 wne wa
  record.42.v3 cab wceq record.42.v1 cv record.42.v2 cv wceq ax-1 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.43.v0 $f setvar v33v0 $.
record.43.v1 $f setvar v33v1 $.
record.43.v2 $f setvar v33v2 $.
record.43.v3 $f wff v33v3 $.
record.43.v4 $f setvar v33v4 $.
record.43.v5 $f class v33v5 $.
record.43.h0 $e |- v33v3 $.
record.43.h1 $e |- ( v33v3 -> ( A. v33v4 FullFun v33v5 = ( ( ( _I o. v33v5 ) \ ( ~ _I o. v33v5 ) ) u. ( ~ dom ( ( _I o. v33v5 ) \ ( ~ _I o. v33v5 ) ) X. { (/) } ) ) -> -. A. v33v0 v33v0 = v33v2 ) ) $.
record.43 $p |- ( -. A. v33v0 v33v0 = v33v1 -> ( v33v2 = v33v1 -> A. v33v0 v33v2 = v33v1 ) ) $=
  record.43.v0 cv record.43.v2 cv wceq record.43.v0 wal wn record.43.v0 cv record.43.v1 cv wceq record.43.v0 wal wn record.43.v2 cv record.43.v1 cv wceq record.43.v2
  cv record.43.v1 cv wceq record.43.v0 wal wi wi record.43.v5 cfullfun cid record.43.v5 ccom cid ccompl record.43.v5 ccom cdif cid record.43.v5 ccom cid
  ccompl record.43.v5 ccom cdif cdm ccompl c0 csn cxp cun wceq record.43.v4 wal record.43.v0 cv record.43.v2 cv wceq record.43.v0 wal wn record.43.v5
  cfullfun cid record.43.v5 ccom cid ccompl record.43.v5 ccom cdif cid record.43.v5 ccom cid ccompl record.43.v5 ccom cdif cdm ccompl c0 csn cxp
  cun wceq record.43.v4 record.43.v5 df-fullfun ax-gen record.43.v3 record.43.v5 cfullfun cid record.43.v5 ccom cid ccompl record.43.v5 ccom cdif cid record.43.v5 ccom cid ccompl
  record.43.v5 ccom cdif cdm ccompl c0 csn cxp cun wceq record.43.v4 wal record.43.v0 cv record.43.v2 cv wceq record.43.v0 wal wn wi record.43.h0
  record.43.h1 ax-mp ax-mp record.43.v2 record.43.v1 record.43.v0 ax-12o ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.44.v0 $f setvar v33v0 $.
record.44.v1 $f setvar v33v1 $.
record.44.v2 $f setvar v33v2 $.
record.44.v3 $f setvar v33v3 $.
record.44.v4 $f setvar v33v4 $.
record.44.v5 $f setvar v33v5 $.
record.44.v6 $f setvar v33v6 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.44.h0 $e |- ( 2nd = { <. v33v4 , v33v5 >. | E. v33v6 v33v4 = <. v33v6 , v33v5 >. } -> v33v3 = v33v2 ) $.
record.44 $p |- A. v33v0 A. v33v1 v33v2 = v33v3 $=
  record.44.v2 cv record.44.v3 cv wceq record.44.v1 wal record.44.v0 record.44.v2 cv record.44.v3 cv wceq record.44.v1 record.44.v2 cv record.44.v3 cv wceq record.44.v2 wal record.44.v2
  cv record.44.v3 cv wceq record.44.v3 cv record.44.v2 cv wceq record.44.v3 wal record.44.v2 cv record.44.v3 cv wceq record.44.v2 wal record.44.v3 cv record.44.v2 cv
  wceq record.44.v3 c2nd record.44.v4 cv record.44.v6 cv record.44.v5 cv cop wceq record.44.v6 wex record.44.v4 record.44.v5 copab wceq record.44.v3 cv record.44.v2 cv wceq
  record.44.v4 record.44.v5 record.44.v6 df-2nd record.44.h0 ax-mp ax-gen record.44.v3 record.44.v2 ax-10 ax-mp record.44.v2 cv record.44.v3 cv wceq record.44.v2 ax-4 ax-mp ax-gen ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 $.
record.45.v0 $f setvar v33v0 $.
record.45.v1 $f setvar v33v1 $.
record.45.v2 $f setvar v33v2 $.
record.45.v3 $f class v33v3 $.
record.45.v4 $f class v33v4 $.
record.45.v5 $f setvar v33v5 $.
record.45.v6 $f setvar v33v6 $.
record.45.v7 $f setvar v33v7 $.
record.45.v8 $f setvar v33v8 $.
record.45.v9 $f setvar v33v9 $.
record.45.v10 $f setvar v33v10 $.
$d v33v8 v33v7 $.
$d v33v8 v33v6 $.
$d v33v7 v33v6 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v9 $.
$d v33v5 v33v10 $.
$d v33v9 v33v10 $.
record.45.h0 $e |- ( ( v33v3 = v33v4 <-> A. v33v5 ( v33v5 e. v33v3 <-> v33v5 e. v33v4 ) ) -> ( 1st = { <. v33v6 , v33v7 >. | E. v33v8 v33v6 = <. v33v7 , v33v8 >. } -> -. v33v2 = v33v0 ) ) $.
record.45 $p |- ( v33v0 = v33v1 -> A. v33v2 v33v0 = v33v1 ) $=
  record.45.v2 cv record.45.v0 cv wceq wn record.45.v0 cv record.45.v1 cv wceq record.45.v0 cv record.45.v1 cv wceq record.45.v2 wal wi c1st record.45.v6 cv
  record.45.v7 cv record.45.v8 cv cop wceq record.45.v8 wex record.45.v6 record.45.v7 copab wceq record.45.v2 cv record.45.v0 cv wceq wn record.45.v6 record.45.v7 record.45.v8 df-1st
  record.45.v3 record.45.v4 wceq record.45.v5 cv record.45.v3 wcel record.45.v5 cv record.45.v4 wcel wb record.45.v5 wal wb c1st record.45.v6 cv record.45.v7 cv record.45.v8 cv
  cop wceq record.45.v8 wex record.45.v6 record.45.v7 copab wceq record.45.v2 cv record.45.v0 cv wceq wn wi record.45.v5 record.45.v9 record.45.v10 record.45.v3 record.45.v4 record.45.v9 record.45.v10
  record.45.v5 ax-ext df-cleq record.45.h0 ax-mp ax-mp record.45.v2 record.45.v0 record.45.v1 ax-12 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.46.v0 $f setvar v33v0 $.
record.46.v1 $f setvar v33v1 $.
record.46.v2 $f setvar v33v2 $.
record.46.v3 $f class v33v3 $.
record.46.v4 $f setvar v33v4 $.
record.46.v5 $f setvar v33v5 $.
record.46.v6 $f class v33v6 $.
record.46.h0 $e |- ( A. v33v2 ~P1 v33v3 = ( ~P v33v3 i^i 1c ) -> v33v4 = v33v0 ) $.
record.46.h1 $e |- ( A. v33v5 ~P1 v33v6 = ( ~P v33v6 i^i 1c ) -> v33v4 e. v33v1 ) $.
record.46 $p |- v33v0 e. v33v1 $=
  record.46.v4 cv record.46.v1 cv wcel record.46.v0 cv record.46.v1 cv wcel record.46.v6 cpw1 record.46.v6 cpw c1c cin wceq record.46.v5 wal record.46.v4 cv record.46.v1
  cv wcel record.46.v6 cpw1 record.46.v6 cpw c1c cin wceq record.46.v5 record.46.v6 df-pw1 ax-gen record.46.h1 ax-mp record.46.v4 cv record.46.v0 cv wceq record.46.v4 cv
  record.46.v1 cv wcel record.46.v0 cv record.46.v1 cv wcel wi record.46.v3 cpw1 record.46.v3 cpw c1c cin wceq record.46.v2 wal record.46.v4 cv record.46.v0 cv
  wceq record.46.v3 cpw1 record.46.v3 cpw c1c cin wceq record.46.v2 record.46.v3 df-pw1 ax-gen record.46.h0 ax-mp record.46.v4 record.46.v0 record.46.v1 ax-13 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.47.v0 $f setvar v33v0 $.
record.47.v1 $f setvar v33v1 $.
record.47.v2 $f setvar v33v2 $.
record.47.v3 $f wff v33v3 $.
record.47.v4 $f setvar v33v4 $.
record.47.v5 $f setvar v33v5 $.
record.47.v6 $f setvar v33v6 $.
$d v33v4 v33v2 $.
$d v33v4 v33v0 $.
$d v33v2 v33v1 $.
$d v33v2 v33v0 $.
$d v33v1 v33v0 $.
record.47.h0 $e |- v33v3 $.
record.47.h1 $e |- ( A. v33v4 A. v33v5 Can = { v33v6 | ~P1 v33v6 ~~ v33v6 } -> ( v33v3 -> ( v33v4 e. v33v0 <-> v33v4 e. v33v2 ) ) ) $.
record.47 $p |- ( v33v0 = v33v1 -> v33v2 = v33v1 ) $=
  record.47.v0 cv record.47.v2 cv wceq record.47.v0 cv record.47.v1 cv wceq record.47.v2 cv record.47.v1 cv wceq wi record.47.v4 cv record.47.v0 cv wcel record.47.v4
  cv record.47.v2 cv wcel wb record.47.v4 wal record.47.v0 cv record.47.v2 cv wceq record.47.v4 cv record.47.v0 cv wcel record.47.v4 cv record.47.v2 cv wcel
  wb record.47.v4 record.47.v3 record.47.v4 cv record.47.v0 cv wcel record.47.v4 cv record.47.v2 cv wcel wb record.47.h0 ccan record.47.v6 cv cpw1 record.47.v6 cv cen
  wbr record.47.v6 cab wceq record.47.v5 wal record.47.v4 wal record.47.v3 record.47.v4 cv record.47.v0 cv wcel record.47.v4 cv record.47.v2 cv wcel wb wi ccan
  record.47.v6 cv cpw1 record.47.v6 cv cen wbr record.47.v6 cab wceq record.47.v5 wal record.47.v4 ccan record.47.v6 cv cpw1 record.47.v6 cv cen wbr record.47.v6
  cab wceq record.47.v5 record.47.v6 df-can ax-gen ax-gen record.47.h1 ax-mp ax-mp ax-gen record.47.v0 record.47.v2 record.47.v4 ax-ext ax-mp record.47.v0 record.47.v2 record.47.v1 ax-8 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.48.v0 $f wff v33v0 $.
record.48.v1 $f wff v33v1 $.
record.48.v2 $f setvar v33v2 $.
record.48.v3 $f class v33v3 $.
record.48.v4 $f class v33v4 $.
record.48.v5 $f setvar v33v5 $.
record.48.v6 $f setvar v33v6 $.
record.48.v7 $f setvar v33v7 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v6 $.
$d v33v5 v33v7 $.
$d v33v6 v33v7 $.
record.48.h0 $e |- ( v33v1 -> v33v0 ) $.
record.48.h1 $e |- A. v33v2 ( A. v33v2 ( v33v3 = v33v4 <-> A. v33v5 ( v33v5 e. v33v3 <-> v33v5 e. v33v4 ) ) -> v33v1 ) $.
record.48 $p |- v33v0 $=
  record.48.v1 record.48.v0 record.48.v3 record.48.v4 wceq record.48.v5 cv record.48.v3 wcel record.48.v5 cv record.48.v4 wcel wb record.48.v5 wal wb record.48.v2 wal record.48.v1 record.48.v3 record.48.v4
  wceq record.48.v5 cv record.48.v3 wcel record.48.v5 cv record.48.v4 wcel wb record.48.v5 wal wb record.48.v2 record.48.v5 record.48.v6 record.48.v7 record.48.v3 record.48.v4 record.48.v6 record.48.v7 record.48.v5
  ax-ext df-cleq ax-gen record.48.v3 record.48.v4 wceq record.48.v5 cv record.48.v3 wcel record.48.v5 cv record.48.v4 wcel wb record.48.v5 wal wb record.48.v2 wal record.48.v1 wi
  record.48.v2 wal record.48.v3 record.48.v4 wceq record.48.v5 cv record.48.v3 wcel record.48.v5 cv record.48.v4 wcel wb record.48.v5 wal wb record.48.v2 wal record.48.v1 wi record.48.h1
  record.48.v3 record.48.v4 wceq record.48.v5 cv record.48.v3 wcel record.48.v5 cv record.48.v4 wcel wb record.48.v5 wal wb record.48.v2 wal record.48.v1 wi record.48.v2 ax-4 ax-mp
  ax-mp record.48.h0 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.49.v0 $f setvar v33v0 $.
record.49.v1 $f setvar v33v1 $.
record.49.v2 $f wff v33v2 $.
record.49.v3 $f wff v33v3 $.
record.49.v4 $f setvar v33v4 $.
record.49.v5 $f setvar v33v5 $.
record.49.h0 $e |- v33v3 $.
record.49.h1 $e |- ( A. v33v4 ( v33v4 = v33v5 -> v33v3 ) -> A. v33v1 v33v2 ) $.
record.49.h2 $e |- v33v0 = v33v1 $.
record.49 $p |- A. v33v0 ( v33v0 = v33v1 -> v33v2 ) $=
  record.49.v2 record.49.v1 wal record.49.v0 cv record.49.v1 cv wceq record.49.v2 wi record.49.v0 wal record.49.v4 cv record.49.v5 cv wceq record.49.v3 wi record.49.v4 wal record.49.v2
  record.49.v1 wal record.49.v4 cv record.49.v5 cv wceq record.49.v3 wi record.49.v4 record.49.v3 record.49.v4 cv record.49.v5 cv wceq record.49.v3 wi record.49.h0 record.49.v3 record.49.v4 cv
  record.49.v5 cv wceq ax-1 ax-mp ax-gen record.49.h1 ax-mp record.49.v0 cv record.49.v1 cv wceq record.49.v2 record.49.v1 wal record.49.v0 cv record.49.v1 cv wceq record.49.v2
  wi record.49.v0 wal wi record.49.h2 record.49.v2 record.49.v0 record.49.v1 ax-11 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.50.v0 $f setvar v33v0 $.
record.50.v1 $f wff v33v1 $.
record.50.v2 $f setvar v33v2 $.
record.50.v3 $f setvar v33v3 $.
record.50.v4 $f setvar v33v4 $.
record.50.v5 $f class v33v5 $.
record.50.v6 $f class v33v6 $.
record.50.v7 $f setvar v33v7 $.
record.50.v8 $f setvar v33v8 $.
record.50.v9 $f setvar v33v9 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v8 $.
$d v33v7 v33v9 $.
$d v33v4 v33v3 $.
$d v33v8 v33v9 $.
record.50.h0 $e |- ( Nn = |^| { v33v3 | ( 0c e. v33v3 /\ A. v33v4 e. v33v3 ( v33v4 +c 1c ) e. v33v3 ) } -> ( ( v33v5 = v33v6 <-> A. v33v7 ( v33v7 e. v33v5 <-> v33v7 e. v33v6 ) ) -> v33v2 = v33v0 ) ) $.
record.50 $p |- ( A. v33v0 v33v1 -> A. v33v2 ( v33v2 = v33v0 -> v33v1 ) ) $=
  record.50.v2 cv record.50.v0 cv wceq record.50.v1 record.50.v0 wal record.50.v2 cv record.50.v0 cv wceq record.50.v1 wi record.50.v2 wal wi record.50.v5 record.50.v6 wceq record.50.v7
  cv record.50.v5 wcel record.50.v7 cv record.50.v6 wcel wb record.50.v7 wal wb record.50.v2 cv record.50.v0 cv wceq record.50.v7 record.50.v8 record.50.v9 record.50.v5 record.50.v6 record.50.v8
  record.50.v9 record.50.v7 ax-ext df-cleq cnnc c0c record.50.v3 cv wcel record.50.v4 cv c1c cplc record.50.v3 cv wcel record.50.v4 record.50.v3 cv wral wa record.50.v3
  cab cint wceq record.50.v5 record.50.v6 wceq record.50.v7 cv record.50.v5 wcel record.50.v7 cv record.50.v6 wcel wb record.50.v7 wal wb record.50.v2 cv record.50.v0 cv
  wceq wi record.50.v4 record.50.v3 df-nnc record.50.h0 ax-mp ax-mp record.50.v1 record.50.v2 record.50.v0 ax-11 ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 $.
record.51.v0 $f wff v33v0 $.
record.51.v1 $f setvar v33v1 $.
record.51.v2 $f setvar v33v2 $.
record.51.v3 $f setvar v33v3 $.
record.51.v4 $f setvar v33v4 $.
record.51.v5 $f setvar v33v5 $.
record.51.v6 $f setvar v33v6 $.
record.51.v7 $f setvar v33v7 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v3 v33v2 $.
record.51.h0 $e |- -. A. v33v1 -. A. v33v1 ( Fns = { <. v33v2 , v33v3 >. | v33v2 Fn v33v3 } -> ( <_[fin] = { v33v4 | E. v33v5 E. v33v6 ( v33v4 = << v33v5 , v33v6 >> /\ E. v33v7 e. Nn v33v6 = ( v33v5 +c v33v7 ) ) } -> v33v0 ) ) $.
record.51 $p |- v33v0 $=
  clefin record.51.v4 cv record.51.v5 cv record.51.v6 cv copk wceq record.51.v6 cv record.51.v5 cv record.51.v7 cv cplc wceq record.51.v7 cnnc wrex wa record.51.v6
  wex record.51.v5 wex record.51.v4 cab wceq record.51.v0 record.51.v4 record.51.v5 record.51.v6 record.51.v7 df-lefin cfns record.51.v2 cv record.51.v3 cv wfn record.51.v2 record.51.v3 copab wceq
  clefin record.51.v4 cv record.51.v5 cv record.51.v6 cv copk wceq record.51.v6 cv record.51.v5 cv record.51.v7 cv cplc wceq record.51.v7 cnnc wrex wa record.51.v6
  wex record.51.v5 wex record.51.v4 cab wceq record.51.v0 wi record.51.v2 record.51.v3 df-fns cfns record.51.v2 cv record.51.v3 cv wfn record.51.v2 record.51.v3 copab wceq clefin
  record.51.v4 cv record.51.v5 cv record.51.v6 cv copk wceq record.51.v6 cv record.51.v5 cv record.51.v7 cv cplc wceq record.51.v7 cnnc wrex wa record.51.v6 wex
  record.51.v5 wex record.51.v4 cab wceq record.51.v0 wi wi record.51.v1 wal wn record.51.v1 wal wn cfns record.51.v2 cv record.51.v3 cv wfn record.51.v2 record.51.v3
  copab wceq clefin record.51.v4 cv record.51.v5 cv record.51.v6 cv copk wceq record.51.v6 cv record.51.v5 cv record.51.v7 cv cplc wceq record.51.v7 cnnc wrex
  wa record.51.v6 wex record.51.v5 wex record.51.v4 cab wceq record.51.v0 wi wi record.51.h0 cfns record.51.v2 cv record.51.v3 cv wfn record.51.v2 record.51.v3 copab wceq
  clefin record.51.v4 cv record.51.v5 cv record.51.v6 cv copk wceq record.51.v6 cv record.51.v5 cv record.51.v7 cv cplc wceq record.51.v7 cnnc wrex wa record.51.v6
  wex record.51.v5 wex record.51.v4 cab wceq record.51.v0 wi wi record.51.v1 ax-6o ax-mp ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.52.v0 $f setvar v33v0 $.
record.52.v1 $f setvar v33v1 $.
record.52.v2 $f setvar v33v2 $.
record.52.v3 $f wff v33v3 $.
record.52.v4 $f setvar v33v4 $.
record.52.v5 $f wff v33v5 $.
record.52.v6 $f setvar v33v6 $.
record.52.h0 $e |- ( ( A. v33v2 v33v3 -> v33v3 ) -> v33v4 = v33v2 ) $.
record.52.h1 $e |- ( ( A. v33v2 v33v5 -> A. v33v4 ( v33v4 = v33v2 -> v33v5 ) ) -> v33v6 = v33v0 ) $.
record.52.h2 $e |- ( A. v33v2 v33v3 -> v33v3 ) $.
record.52.h3 $e |- v33v6 e. v33v1 $.
record.52 $p |- v33v0 e. v33v1 $=
  record.52.v6 cv record.52.v1 cv wcel record.52.v0 cv record.52.v1 cv wcel record.52.h3 record.52.v6 cv record.52.v0 cv wceq record.52.v6 cv record.52.v1 cv wcel record.52.v0
  cv record.52.v1 cv wcel wi record.52.v5 record.52.v2 wal record.52.v4 cv record.52.v2 cv wceq record.52.v5 wi record.52.v4 wal wi record.52.v6 cv record.52.v0 cv
  wceq record.52.v4 cv record.52.v2 cv wceq record.52.v5 record.52.v2 wal record.52.v4 cv record.52.v2 cv wceq record.52.v5 wi record.52.v4 wal wi record.52.v3 record.52.v2 wal
  record.52.v3 wi record.52.v4 cv record.52.v2 cv wceq record.52.h2 record.52.h0 ax-mp record.52.v5 record.52.v4 record.52.v2 ax-11 ax-mp record.52.h1 ax-mp record.52.v6 record.52.v0 record.52.v1 ax-13 ax-mp
  ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 v33v12 v33v13 v33v14 v33v15 v33v16 v33v17 $.
record.53.v0 $f wff v33v0 $.
record.53.v1 $f setvar v33v1 $.
record.53.v2 $f setvar v33v2 $.
record.53.v3 $f class v33v3 $.
record.53.v4 $f class v33v4 $.
record.53.v5 $f setvar v33v5 $.
record.53.v6 $f setvar v33v6 $.
record.53.v7 $f setvar v33v7 $.
record.53.v8 $f setvar v33v8 $.
record.53.v9 $f setvar v33v9 $.
record.53.v10 $f setvar v33v10 $.
record.53.v11 $f class v33v11 $.
record.53.v12 $f class v33v12 $.
record.53.v13 $f setvar v33v13 $.
record.53.v14 $f setvar v33v14 $.
record.53.v15 $f setvar v33v15 $.
record.53.v16 $f setvar v33v16 $.
record.53.v17 $f setvar v33v17 $.
$d v33v13 v33v12 $.
$d v33v13 v33v11 $.
$d v33v13 v33v6 $.
$d v33v13 v33v14 $.
$d v33v13 v33v15 $.
$d v33v12 v33v6 $.
$d v33v11 v33v6 $.
$d v33v10 v33v6 $.
$d v33v9 v33v6 $.
$d v33v8 v33v6 $.
$d v33v5 v33v4 $.
$d v33v5 v33v3 $.
$d v33v5 v33v16 $.
$d v33v5 v33v17 $.
$d v33v14 v33v15 $.
$d v33v16 v33v17 $.
record.53.h0 $e |- ( A. v33v1 A. v33v2 ( v33v3 = v33v4 <-> A. v33v5 ( v33v5 e. v33v3 <-> v33v5 e. v33v4 ) ) -> ( A. v33v6 A. v33v7 A. v33v8 A. v33v9 A. v33v10 ( v33v11 = v33v12 <-> A. v33v13 ( v33v13 e. v33v11 <-> v33v13 e. v33v12 ) ) -> v33v0 ) ) $.
record.53 $p |- v33v0 $=
  record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10 wal record.53.v9 wal record.53.v8 wal record.53.v7
  wal record.53.v6 wal record.53.v0 record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10 wal record.53.v9
  wal record.53.v8 wal record.53.v7 wal record.53.v6 record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10
  wal record.53.v9 wal record.53.v8 wal record.53.v7 record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10
  wal record.53.v9 wal record.53.v8 record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10 wal record.53.v9
  record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10 record.53.v13 record.53.v14 record.53.v15 record.53.v11 record.53.v12 record.53.v14
  record.53.v15 record.53.v13 ax-ext df-cleq ax-gen ax-gen ax-gen ax-gen ax-gen record.53.v3 record.53.v4 wceq record.53.v5 cv record.53.v3 wcel record.53.v5 cv record.53.v4 wcel wb record.53.v5
  wal wb record.53.v2 wal record.53.v1 wal record.53.v11 record.53.v12 wceq record.53.v13 cv record.53.v11 wcel record.53.v13 cv record.53.v12 wcel wb record.53.v13 wal wb record.53.v10
  wal record.53.v9 wal record.53.v8 wal record.53.v7 wal record.53.v6 wal record.53.v0 wi record.53.v3 record.53.v4 wceq record.53.v5 cv record.53.v3 wcel record.53.v5 cv record.53.v4 wcel
  wb record.53.v5 wal wb record.53.v2 wal record.53.v1 record.53.v3 record.53.v4 wceq record.53.v5 cv record.53.v3 wcel record.53.v5 cv record.53.v4 wcel wb record.53.v5 wal wb
  record.53.v2 record.53.v5 record.53.v16 record.53.v17 record.53.v3 record.53.v4 record.53.v16 record.53.v17 record.53.v5 ax-ext df-cleq ax-gen ax-gen record.53.h0 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.54.v0 $f setvar v33v0 $.
record.54.v1 $f setvar v33v1 $.
record.54.v2 $f wff v33v2 $.
record.54.v3 $f setvar v33v3 $.
record.54.v4 $f setvar v33v4 $.
record.54.v5 $f setvar v33v5 $.
record.54.v6 $f setvar v33v6 $.
record.54.h0 $e |- ( v33v0 e. v33v1 -> ( v33v0 e. v33v3 -> v33v2 ) ) $.
record.54.h1 $e |- ( v33v4 e. v33v5 -> v33v1 = v33v3 ) $.
record.54.h2 $e |- v33v6 = v33v5 $.
record.54.h3 $e |- v33v4 e. v33v6 $.
record.54 $p |- ( v33v0 e. v33v1 -> v33v2 ) $=
  record.54.v0 cv record.54.v1 cv wcel record.54.v0 cv record.54.v3 cv wcel wi record.54.v0 cv record.54.v1 cv wcel record.54.v2 wi record.54.v1 cv record.54.v3 cv
  wceq record.54.v0 cv record.54.v1 cv wcel record.54.v0 cv record.54.v3 cv wcel wi record.54.v4 cv record.54.v5 cv wcel record.54.v1 cv record.54.v3 cv wceq
  record.54.v4 cv record.54.v6 cv wcel record.54.v4 cv record.54.v5 cv wcel record.54.h3 record.54.v6 cv record.54.v5 cv wceq record.54.v4 cv record.54.v6 cv wcel record.54.v4
  cv record.54.v5 cv wcel wi record.54.h2 record.54.v6 record.54.v5 record.54.v4 ax-14 ax-mp ax-mp record.54.h1 ax-mp record.54.v1 record.54.v3 record.54.v0 ax-14 ax-mp record.54.v0 cv record.54.v1
  cv wcel record.54.v0 cv record.54.v3 cv wcel record.54.v2 wi wi record.54.v0 cv record.54.v1 cv wcel record.54.v0 cv record.54.v3 cv wcel wi record.54.v0
  cv record.54.v1 cv wcel record.54.v2 wi wi record.54.h0 record.54.v0 cv record.54.v1 cv wcel record.54.v0 cv record.54.v3 cv wcel record.54.v2 ax-2 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.55.v0 $f setvar v33v0 $.
record.55.v1 $f setvar v33v1 $.
record.55.v2 $f setvar v33v2 $.
record.55.v3 $f wff v33v3 $.
record.55.v4 $f setvar v33v4 $.
record.55.h0 $e |- A. v33v4 -. A. v33v0 v33v0 = v33v1 $.
record.55 $p |- A. v33v0 ( v33v0 = v33v1 -> A. v33v2 ( v33v0 = v33v1 -> ( v33v3 -> A. v33v0 ( v33v0 = v33v1 -> v33v3 ) ) ) ) $=
  record.55.v0 cv record.55.v1 cv wceq record.55.v0 cv record.55.v1 cv wceq record.55.v3 record.55.v0 cv record.55.v1 cv wceq record.55.v3 wi record.55.v0 wal wi wi
  record.55.v2 wal wi record.55.v0 record.55.v0 cv record.55.v1 cv wceq record.55.v3 record.55.v0 cv record.55.v1 cv wceq record.55.v3 wi record.55.v0 wal wi wi record.55.v2
  wal record.55.v0 cv record.55.v1 cv wceq record.55.v0 cv record.55.v1 cv wceq record.55.v3 record.55.v0 cv record.55.v1 cv wceq record.55.v3 wi record.55.v0 wal wi
  wi record.55.v2 wal wi record.55.v0 cv record.55.v1 cv wceq record.55.v3 record.55.v0 cv record.55.v1 cv wceq record.55.v3 wi record.55.v0 wal wi wi record.55.v2
  record.55.v0 cv record.55.v1 cv wceq record.55.v0 wal wn record.55.v0 cv record.55.v1 cv wceq record.55.v3 record.55.v0 cv record.55.v1 cv wceq record.55.v3 wi record.55.v0
  wal wi wi record.55.v0 cv record.55.v1 cv wceq record.55.v0 wal wn record.55.v4 wal record.55.v0 cv record.55.v1 cv wceq record.55.v0 wal wn record.55.h0
  record.55.v0 cv record.55.v1 cv wceq record.55.v0 wal wn record.55.v4 ax-4 ax-mp record.55.v3 record.55.v0 record.55.v1 ax-11o ax-mp ax-gen record.55.v0 cv record.55.v1 cv wceq
  record.55.v3 record.55.v0 cv record.55.v1 cv wceq record.55.v3 wi record.55.v0 wal wi wi record.55.v2 wal record.55.v0 cv record.55.v1 cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.56.v0 $f setvar v33v0 $.
record.56.v1 $f wff v33v1 $.
record.56.v2 $f wff v33v2 $.
record.56.v3 $f wff v33v3 $.
record.56.h0 $e |- v33v3 $.
record.56.h1 $e |- ( v33v3 -> v33v2 ) $.
record.56 $p |- A. v33v0 ( A. v33v0 v33v1 -> A. v33v0 A. v33v0 v33v2 ) $=
  record.56.v1 record.56.v0 wal record.56.v2 record.56.v0 wal record.56.v0 wal wi record.56.v0 record.56.v1 record.56.v2 record.56.v0 wal wi record.56.v0 wal record.56.v1 record.56.v0 wal record.56.v2 record.56.v0
  wal record.56.v0 wal wi record.56.v1 record.56.v2 record.56.v0 wal wi record.56.v0 record.56.v2 record.56.v0 wal record.56.v1 record.56.v2 record.56.v0 wal wi record.56.v2 record.56.v0 record.56.v3 record.56.v2
  record.56.h0 record.56.h1 ax-mp ax-gen record.56.v2 record.56.v0 wal record.56.v1 ax-1 ax-mp ax-gen record.56.v1 record.56.v2 record.56.v0 wal record.56.v0 ax-5 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.57.v0 $f setvar v33v0 $.
record.57.v1 $f wff v33v1 $.
record.57.v2 $f setvar v33v2 $.
record.57.v3 $f class v33v3 $.
record.57.v4 $f class v33v4 $.
record.57.h0 $e |- A. v33v0 ( A. v33v0 A. v33v2 ( v33v3 |` v33v4 ) = ( v33v3 i^i ( v33v4 X. _V ) ) -> v33v1 ) $.
record.57 $p |- A. v33v0 v33v1 $=
  record.57.v3 record.57.v4 cres record.57.v3 record.57.v4 cvv cxp cin wceq record.57.v2 wal record.57.v0 wal record.57.v0 wal record.57.v1 record.57.v0 wal record.57.v3 record.57.v4 cres record.57.v3
  record.57.v4 cvv cxp cin wceq record.57.v2 wal record.57.v0 wal record.57.v0 record.57.v3 record.57.v4 cres record.57.v3 record.57.v4 cvv cxp cin wceq record.57.v2 wal record.57.v0
  record.57.v3 record.57.v4 cres record.57.v3 record.57.v4 cvv cxp cin wceq record.57.v2 record.57.v3 record.57.v4 df-res ax-gen ax-gen ax-gen record.57.v3 record.57.v4 cres record.57.v3 record.57.v4 cvv
  cxp cin wceq record.57.v2 wal record.57.v0 wal record.57.v1 wi record.57.v0 wal record.57.v3 record.57.v4 cres record.57.v3 record.57.v4 cvv cxp cin wceq record.57.v2 wal
  record.57.v0 wal record.57.v0 wal record.57.v1 record.57.v0 wal wi record.57.h0 record.57.v3 record.57.v4 cres record.57.v3 record.57.v4 cvv cxp cin wceq record.57.v2 wal record.57.v0 wal
  record.57.v1 record.57.v0 ax-5 ax-mp ax-mp
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.58.v0 $f setvar v33v0 $.
record.58.v1 $f setvar v33v1 $.
record.58.v2 $f setvar v33v2 $.
record.58.v3 $f setvar v33v3 $.
record.58.v4 $f setvar v33v4 $.
record.58.v5 $f setvar v33v5 $.
record.58.v6 $f setvar v33v6 $.
record.58.v7 $f setvar v33v7 $.
record.58.v8 $f setvar v33v8 $.
record.58.v9 $f setvar v33v9 $.
$d v33v8 v33v7 $.
$d v33v8 v33v6 $.
$d v33v8 v33v5 $.
$d v33v8 v33v4 $.
$d v33v7 v33v6 $.
$d v33v7 v33v5 $.
$d v33v7 v33v4 $.
$d v33v6 v33v5 $.
$d v33v6 v33v4 $.
$d v33v5 v33v4 $.
$d v33v1 v33v0 $.
record.58.h0 $e |- ( E. v33v4 A. v33v5 A. v33v6 A. v33v7 ( << { { v33v5 } } , << v33v6 , v33v7 >> >> e. v33v4 <-> << v33v5 , v33v6 >> e. v33v8 ) -> v33v9 = v33v2 ) $.
record.58.h1 $e |- v33v9 e. v33v3 $.
record.58 $p |- A. v33v0 ( v33v0 = v33v1 -> v33v2 e. v33v3 ) $=
  record.58.v0 cv record.58.v1 cv wceq record.58.v2 cv record.58.v3 cv wcel wi record.58.v0 record.58.v2 cv record.58.v3 cv wcel record.58.v0 cv record.58.v1 cv wceq
  record.58.v2 cv record.58.v3 cv wcel wi record.58.v9 cv record.58.v3 cv wcel record.58.v2 cv record.58.v3 cv wcel record.58.h1 record.58.v9 cv record.58.v2 cv wceq
  record.58.v9 cv record.58.v3 cv wcel record.58.v2 cv record.58.v3 cv wcel wi record.58.v5 cv csn csn record.58.v6 cv record.58.v7 cv copk copk record.58.v4
  cv wcel record.58.v5 cv record.58.v6 cv copk record.58.v8 cv wcel wb record.58.v7 wal record.58.v6 wal record.58.v5 wal record.58.v4 wex record.58.v9 cv record.58.v2
  cv wceq record.58.v8 record.58.v4 record.58.v5 record.58.v6 record.58.v7 ax-ins3 record.58.h0 ax-mp record.58.v9 record.58.v2 record.58.v3 ax-13 ax-mp ax-mp record.58.v2 cv record.58.v3 cv wcel record.58.v0
  cv record.58.v1 cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.59.v0 $f setvar v33v0 $.
record.59.v1 $f setvar v33v1 $.
record.59.v2 $f setvar v33v2 $.
record.59.v3 $f setvar v33v3 $.
record.59.v4 $f setvar v33v4 $.
record.59.v5 $f class v33v5 $.
$d v33v1 v33v0 $.
record.59 $p |- A. v33v0 ( v33v0 = v33v1 -> A. v33v2 A. v33v3 A. v33v4 ( Fun v33v5 <-> ( v33v5 o. `' v33v5 ) C_ _I ) ) $=
  record.59.v0 cv record.59.v1 cv wceq record.59.v5 wfun record.59.v5 record.59.v5 ccnv ccom cid wss wb record.59.v4 wal record.59.v3 wal record.59.v2 wal wi record.59.v0
  record.59.v5 wfun record.59.v5 record.59.v5 ccnv ccom cid wss wb record.59.v4 wal record.59.v3 wal record.59.v2 wal record.59.v0 cv record.59.v1 cv wceq record.59.v5 wfun
  record.59.v5 record.59.v5 ccnv ccom cid wss wb record.59.v4 wal record.59.v3 wal record.59.v2 wal wi record.59.v5 wfun record.59.v5 record.59.v5 ccnv ccom cid wss
  wb record.59.v4 wal record.59.v3 wal record.59.v2 record.59.v5 wfun record.59.v5 record.59.v5 ccnv ccom cid wss wb record.59.v4 wal record.59.v3 record.59.v5 wfun record.59.v5 record.59.v5
  ccnv ccom cid wss wb record.59.v4 record.59.v5 df-fun ax-gen ax-gen ax-gen record.59.v5 wfun record.59.v5 record.59.v5 ccnv ccom cid wss wb record.59.v4 wal
  record.59.v3 wal record.59.v2 wal record.59.v0 cv record.59.v1 cv wceq ax-1 ax-mp ax-gen
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 $.
record.60.v0 $f setvar v33v0 $.
record.60.v1 $f setvar v33v1 $.
record.60.v2 $f setvar v33v2 $.
record.60.v3 $f setvar v33v3 $.
record.60.v4 $f setvar v33v4 $.
record.60.v5 $f wff v33v5 $.
record.60.v6 $f wff v33v6 $.
record.60.h0 $e |- v33v6 $.
record.60.h1 $e |- ( v33v6 -> A. v33v4 A. v33v3 v33v5 ) $.
record.60 $p |- A. v33v0 A. v33v1 A. v33v2 ( v33v2 = v33v3 -> A. v33v4 v33v5 ) $=
  record.60.v2 cv record.60.v3 cv wceq record.60.v5 record.60.v4 wal wi record.60.v2 wal record.60.v1 wal record.60.v0 record.60.v2 cv record.60.v3 cv wceq record.60.v5 record.60.v4 wal
  wi record.60.v2 wal record.60.v1 record.60.v2 cv record.60.v3 cv wceq record.60.v5 record.60.v4 wal wi record.60.v2 record.60.v5 record.60.v4 wal record.60.v2 cv record.60.v3 cv wceq
  record.60.v5 record.60.v4 wal wi record.60.v5 record.60.v3 wal record.60.v4 wal record.60.v5 record.60.v4 wal record.60.v5 record.60.v3 wal record.60.v4 record.60.v5 record.60.v3 wal record.60.v4 wal record.60.v5
  record.60.v3 wal record.60.v6 record.60.v5 record.60.v3 wal record.60.v4 wal record.60.h0 record.60.h1 ax-mp record.60.v5 record.60.v3 wal record.60.v4 ax-4 ax-mp ax-gen record.60.v5 record.60.v3 wal record.60.v5
  wi record.60.v4 wal record.60.v5 record.60.v3 wal record.60.v4 wal record.60.v5 record.60.v4 wal wi record.60.v5 record.60.v3 wal record.60.v5 wi record.60.v4 record.60.v5 record.60.v3 ax-4 ax-gen
  record.60.v5 record.60.v3 wal record.60.v5 record.60.v4 ax-5 ax-mp ax-mp record.60.v5 record.60.v4 wal record.60.v2 cv record.60.v3 cv wceq ax-1 ax-mp ax-gen ax-gen ax-gen
$.
$}
