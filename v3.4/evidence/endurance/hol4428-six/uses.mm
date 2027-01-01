$c ! ( ) , -> . /\ 1-1 : = ==> ? ?! @ F. T. [ \ \/ ] bool ind onto term type typedef var wff |- |= ~ $.
${ $v al x $. v33h0.0 $f type al $. v33h0.1 $f var x $. tv $a term x : al $. $}
${ $v al be $. v33h1.0 $f type al $. v33h1.1 $f type be $. ht $a type ( al -> be ) $. $}
${ hb $a type bool $. $}
${ hi $a type ind $. $}
${ $v F T $. v33h4.0 $f term F $. v33h4.1 $f term T $. kc $a term ( F T ) $. $}
${ $v al x T $. v33h5.0 $f type al $. v33h5.1 $f var x $. v33h5.2 $f term T $. kl $a term \ x : al . T $. $}
${ ke $a term = $. $}
${ kt $a term T. $. $}
${ $v A B F $. v33h8.0 $f term A $. v33h8.1 $f term B $. v33h8.2 $f term F $. kbr $a term [ A F B ] $. $}
${ $v A B $. v33h9.0 $f term A $. v33h9.1 $f term B $. kct $a term ( A , B ) $. $}
${ $v A B $. v33h10.0 $f term A $. v33h10.1 $f term B $. wffMMJ2 $a wff A |= B $. $}
${ $v al A $. v33h11.0 $f type al $. v33h11.1 $f term A $. wffMMJ2t $a wff A : al $. $}
${ $v R S T $. v33h12.0 $f term R $. v33h12.1 $f term S $. v33h12.2 $f term T $. v33h12.3 $e |- R |= S $. v33h12.4 $e |- S |= T $. ax-syl $a |- R |= T $. $}
${ $v R S T $. v33h13.0 $f term R $. v33h13.1 $f term S $. v33h13.2 $f term T $. v33h13.3 $e |- R |= S $. v33h13.4 $e |- R |= T $. ax-jca $a |- R |= ( S , T ) $. $}
${ $v R S $. v33h14.0 $f term R $. v33h14.1 $f term S $. v33h14.2 $e |- R : bool $. v33h14.3 $e |- S : bool $. ax-simpl $a |- ( R , S ) |= R $. $}
${ $v R S $. v33h15.0 $f term R $. v33h15.1 $f term S $. v33h15.2 $e |- R : bool $. v33h15.3 $e |- S : bool $. ax-simpr $a |- ( R , S ) |= S $. $}
${ $v R $. v33h16.0 $f term R $. v33h16.1 $e |- R : bool $. ax-id $a |- R |= R $. $}
${ $v R $. v33h17.0 $f term R $. v33h17.1 $e |- R : bool $. ax-trud $a |- R |= T. $. $}
${ $v A R $. v33h18.0 $f term A $. v33h18.1 $f term R $. v33h18.2 $e |- R |= A $. ax-cb1 $a |- R : bool $. $}
${ $v A R $. v33h19.0 $f term A $. v33h19.1 $f term R $. v33h19.2 $e |- R |= A $. ax-cb2 $a |- A : bool $. $}
${ $v S T $. v33h20.0 $f term S $. v33h20.1 $f term T $. v33h20.2 $e |- ( S , T ) : bool $. ax-wctl $a |- S : bool $. $}
${ $v S T $. v33h21.0 $f term S $. v33h21.1 $f term T $. v33h21.2 $e |- ( S , T ) : bool $. ax-wctr $a |- T : bool $. $}
${ $v al $. v33h22.0 $f type al $. ax-weq $a |- = : ( al -> ( al -> bool ) ) $. $}
${ $v al A $. v33h23.0 $f type al $. v33h23.1 $f term A $. v33h23.2 $e |- A : al $. ax-refl $a |- T. |= ( ( = A ) A ) $. $}
${ $v A B R $. v33h24.0 $f term A $. v33h24.1 $f term B $. v33h24.2 $f term R $. v33h24.3 $e |- R |= A $. v33h24.4 $e |- R |= ( ( = A ) B ) $. ax-eqmp $a |- R |= B $. $}
${ $v R S T $. v33h25.0 $f term R $. v33h25.1 $f term S $. v33h25.2 $f term T $. v33h25.3 $e |- ( R , S ) |= T $. v33h25.4 $e |- ( R , T ) |= S $. ax-ded $a |- R |= ( ( = S ) T ) $. $}
${ $v S T $. v33h26.0 $f term S $. v33h26.1 $f term T $. v33h26.2 $e |- S : bool $. v33h26.3 $e |- T : bool $. ax-wct $a |- ( S , T ) : bool $. $}
${ $v al be F T $. v33h27.0 $f type al $. v33h27.1 $f type be $. v33h27.2 $f term F $. v33h27.3 $f term T $. v33h27.4 $e |- F : ( al -> be ) $. v33h27.5 $e |- T : al $. ax-wc $a |- ( F T ) : be $. $}
${ $v al be A B F T $. v33h28.0 $f type al $. v33h28.1 $f type be $. v33h28.2 $f term A $. v33h28.3 $f term B $. v33h28.4 $f term F $. v33h28.5 $f term T $. v33h28.6 $e |- F : ( al -> be ) $. v33h28.7 $e |- T : ( al -> be ) $. v33h28.8 $e |- A : al $. v33h28.9 $e |- B : al $. ax-ceq $a |- ( ( ( = F ) T ) , ( ( = A ) B ) ) |= ( ( = ( F A ) ) ( T B ) ) $. $}
${ $v al x $. v33h29.0 $f type al $. v33h29.1 $f var x $. ax-wv $a |- x : al : al $. $}
${ $v al be x T $. v33h30.0 $f type al $. v33h30.1 $f type be $. v33h30.2 $f var x $. v33h30.3 $f term T $. v33h30.4 $e |- T : be $. ax-wl $a |- \ x : al . T : ( al -> be ) $. $}
${ $v al be x A $. v33h31.0 $f type al $. v33h31.1 $f type be $. v33h31.2 $f var x $. v33h31.3 $f term A $. v33h31.4 $e |- A : be $. ax-beta $a |- T. |= ( ( = ( \ x : al . A x : al ) ) A ) $. $}
${ $v al be ga x A B F $. v33h32.0 $f type al $. v33h32.1 $f type be $. v33h32.2 $f type ga $. v33h32.3 $f var x $. v33h32.4 $f term A $. v33h32.5 $f term B $. v33h32.6 $f term F $. v33h32.7 $e |- A : be $. v33h32.8 $e |- B : al $. v33h32.9 $e |- F : ( be -> ga ) $. ax-distrc $a |- T. |= ( ( = ( \ x : al . ( F A ) B ) ) ( ( \ x : al . F B ) ( \ x : al . A B ) ) ) $. $}
${ $v al be x A B R $. v33h33.0 $f type al $. v33h33.1 $f type be $. v33h33.2 $f var x $. v33h33.3 $f term A $. v33h33.4 $f term B $. v33h33.5 $f term R $. v33h33.6 $e |- A : be $. v33h33.7 $e |- B : be $. v33h33.8 $e |- R |= ( ( = A ) B ) $. $d R x $. ax-leq $a |- R |= ( ( = \ x : al . A ) \ x : al . B ) $. $}
${ $v al be ga x y A B $. v33h34.0 $f type al $. v33h34.1 $f type be $. v33h34.2 $f type ga $. v33h34.3 $f var x $. v33h34.4 $f var y $. v33h34.5 $f term A $. v33h34.6 $f term B $. v33h34.7 $e |- A : ga $. v33h34.8 $e |- B : al $. $d B y $. $d x y $. ax-distrl $a |- T. |= ( ( = ( \ x : al . \ y : be . A B ) ) \ y : be . ( \ x : al . A B ) ) $. $}
${ $v al be ga A B F $. v33h35.0 $f type al $. v33h35.1 $f type be $. v33h35.2 $f type ga $. v33h35.3 $f term A $. v33h35.4 $f term B $. v33h35.5 $f term F $. v33h35.6 $e |- F : ( al -> ( be -> ga ) ) $. v33h35.7 $e |- A : al $. v33h35.8 $e |- B : be $. ax-wov $a |- [ A F B ] : ga $. $}
${ $v al be ga A B F $. v33h36.0 $f type al $. v33h36.1 $f type be $. v33h36.2 $f type ga $. v33h36.3 $f term A $. v33h36.4 $f term B $. v33h36.5 $f term F $. v33h36.6 $e |- F : ( al -> ( be -> ga ) ) $. v33h36.7 $e |- A : al $. v33h36.8 $e |- B : be $. df-ov $a |- T. |= ( ( = [ A F B ] ) ( ( F A ) B ) ) $. $}
${ $v al A B R $. v33h37.0 $f type al $. v33h37.1 $f term A $. v33h37.2 $f term B $. v33h37.3 $f term R $. v33h37.4 $e |- A : al $. v33h37.5 $e |- R |= [ A = B ] $. ax-eqtypi $a |- B : al $. $}
${ $v al A B R $. v33h38.0 $f type al $. v33h38.1 $f term A $. v33h38.2 $f term B $. v33h38.3 $f term R $. v33h38.4 $e |- A : al $. v33h38.5 $e |- R |= [ B = A ] $. ax-eqtypri $a |- B : al $. $}
${ $v al be ga x A B $. v33h39.0 $f type al $. v33h39.1 $f type be $. v33h39.2 $f type ga $. v33h39.3 $f var x $. v33h39.4 $f term A $. v33h39.5 $f term B $. v33h39.6 $e |- A : ga $. v33h39.7 $e |- B : al $. ax-hbl1 $a |- T. |= [ ( \ x : al . \ x : be . A B ) = \ x : be . A ] $. $}
${ $v al be x A B $. v33h40.0 $f type al $. v33h40.1 $f type be $. v33h40.2 $f var x $. v33h40.3 $f term A $. v33h40.4 $f term B $. v33h40.5 $e |- A : be $. v33h40.6 $e |- B : al $. $d A x $. ax-17 $a |- T. |= [ ( \ x : al . A B ) = A ] $. $}
${ $v al x y A B C R S $. v33h41.0 $f type al $. v33h41.1 $f var x $. v33h41.2 $f var y $. v33h41.3 $f term A $. v33h41.4 $f term B $. v33h41.5 $f term C $. v33h41.6 $f term R $. v33h41.7 $f term S $. v33h41.8 $e |- R |= A $. v33h41.9 $e |- T. |= [ ( \ x : al . B y : al ) = B ] $. v33h41.10 $e |- T. |= [ ( \ x : al . S y : al ) = S ] $. v33h41.11 $e |- [ x : al = C ] |= [ A = B ] $. v33h41.12 $e |- [ x : al = C ] |= [ R = S ] $. $d B y $. $d S y $. $d x y $. ax-inst $a |- S |= B $. $}
${ tfal $a term F. $. $}
${ tan $a term /\ $. $}
${ tne $a term ~ $. $}
${ tim $a term ==> $. $}
${ tal $a term ! $. $}
${ tex $a term ? $. $}
${ tor $a term \/ $. $}
${ teu $a term ?! $. $}
${ $v al x p $. v33h50.0 $f type al $. v33h50.1 $f var x $. v33h50.2 $f var p $. $d p x $. df-al $a |- T. |= [ ! = \ p : ( al -> bool ) . [ p : ( al -> bool ) = \ x : al . T. ] ] $. $}
${ $v p $. v33h51.0 $f var p $. df-fal $a |- T. |= [ F. = ( ! \ p : bool . p : bool ) ] $. $}
${ $v f p q $. v33h52.0 $f var f $. v33h52.1 $f var p $. v33h52.2 $f var q $. $d f p $. $d f q $. $d p q $. df-an $a |- T. |= [ /\ = \ p : bool . \ q : bool . [ \ f : ( bool -> ( bool -> bool ) ) . [ p : bool f : ( bool -> ( bool -> bool ) ) q : bool ] = \ f : ( bool -> ( bool -> bool ) ) . [ T. f : ( bool -> ( bool -> bool ) ) T. ] ] ] $. $}
${ $v p q $. v33h53.0 $f var p $. v33h53.1 $f var q $. $d p q $. df-im $a |- T. |= [ ==> = \ p : bool . \ q : bool . [ [ p : bool /\ q : bool ] = p : bool ] ] $. $}
${ $v p $. v33h54.0 $f var p $. df-not $a |- T. |= [ ~ = \ p : bool . [ p : bool ==> F. ] ] $. $}
${ $v al x p q $. v33h55.0 $f type al $. v33h55.1 $f var x $. v33h55.2 $f var p $. v33h55.3 $f var q $. $d p q $. $d p x $. $d q x $. df-ex $a |- T. |= [ ? = \ p : ( al -> bool ) . ( ! \ q : bool . [ ( ! \ x : al . [ ( p : ( al -> bool ) x : al ) ==> q : bool ] ) ==> q : bool ] ) ] $. $}
${ $v x p q $. v33h56.0 $f var x $. v33h56.1 $f var p $. v33h56.2 $f var q $. $d p q $. $d p x $. $d q x $. df-or $a |- T. |= [ \/ = \ p : bool . \ q : bool . ( ! \ x : bool . [ [ p : bool ==> x : bool ] ==> [ [ q : bool ==> x : bool ] ==> x : bool ] ] ) ] $. $}
${ $v al x y p $. v33h57.0 $f type al $. v33h57.1 $f var x $. v33h57.2 $f var y $. v33h57.3 $f var p $. $d p x $. $d p y $. $d x y $. df-eu $a |- T. |= [ ?! = \ p : ( al -> bool ) . ( ? \ y : al . ( ! \ x : al . [ ( p : ( al -> bool ) x : al ) = [ x : al = y : al ] ] ) ) ] $. $}
${ $v al A B C $. v33h58.0 $f type al $. v33h58.1 $f term A $. v33h58.2 $f term B $. v33h58.3 $f term C $. wffMMJ2d $a wff typedef al ( A , B ) C $. $}
${ $v al be A B F R $. v33h59.0 $f type al $. v33h59.1 $f type be $. v33h59.2 $f term A $. v33h59.3 $f term B $. v33h59.4 $f term F $. v33h59.5 $f term R $. v33h59.6 $e |- B : al $. v33h59.7 $e |- F : ( al -> bool ) $. v33h59.8 $e |- T. |= ( F B ) $. v33h59.9 $e |- typedef be ( A , R ) F $. ax-wabs $a |- A : ( al -> be ) $. $}
${ $v al be A B F R $. v33h60.0 $f type al $. v33h60.1 $f type be $. v33h60.2 $f term A $. v33h60.3 $f term B $. v33h60.4 $f term F $. v33h60.5 $f term R $. v33h60.6 $e |- B : al $. v33h60.7 $e |- F : ( al -> bool ) $. v33h60.8 $e |- T. |= ( F B ) $. v33h60.9 $e |- typedef be ( A , R ) F $. ax-wrep $a |- R : ( be -> al ) $. $}
${ $v al be x A B F R $. v33h61.0 $f type al $. v33h61.1 $f type be $. v33h61.2 $f var x $. v33h61.3 $f term A $. v33h61.4 $f term B $. v33h61.5 $f term F $. v33h61.6 $f term R $. v33h61.7 $e |- B : al $. v33h61.8 $e |- F : ( al -> bool ) $. v33h61.9 $e |- T. |= ( F B ) $. v33h61.10 $e |- typedef be ( A , R ) F $. $d A x $. $d F x $. $d R x $. ax-tdef $a |- T. |= ( ( ! \ x : be . [ ( A ( R x : be ) ) = x : be ] ) , ( ! \ x : al . [ ( F x : al ) = [ ( R ( A x : al ) ) = x : al ] ] ) ) $. $}
${ $v al be x f $. v33h62.0 $f type al $. v33h62.1 $f type be $. v33h62.2 $f var x $. v33h62.3 $f var f $. $d f x $. ax-eta $a |- T. |= ( ! \ f : ( al -> be ) . [ \ x : al . ( f : ( al -> be ) x : al ) = f : ( al -> be ) ] ) $. $}
${ tf11 $a term 1-1 $. $}
${ tfo $a term onto $. $}
${ tat $a term @ $. $}
${ $v al $. v33h66.0 $f type al $. ax-wat $a |- @ : ( ( al -> bool ) -> al ) $. $}
${ $v al be x y f $. v33h67.0 $f type al $. v33h67.1 $f type be $. v33h67.2 $f var x $. v33h67.3 $f var y $. v33h67.4 $f var f $. $d f x $. $d f y $. $d x y $. df-f11 $a |- T. |= [ 1-1 = \ f : ( al -> be ) . ( ! \ x : al . ( ! \ y : al . [ [ ( f : ( al -> be ) x : al ) = ( f : ( al -> be ) y : al ) ] ==> [ x : al = y : al ] ] ) ) ] $. $}
${ $v al be x y f $. v33h68.0 $f type al $. v33h68.1 $f type be $. v33h68.2 $f var x $. v33h68.3 $f var y $. v33h68.4 $f var f $. $d f x $. $d f y $. $d x y $. df-fo $a |- T. |= [ onto = \ f : ( al -> be ) . ( ! \ y : be . ( ? \ x : al . [ y : be = ( f : ( al -> be ) x : al ) ] ) ) ] $. $}
${ $v al x p $. v33h69.0 $f type al $. v33h69.1 $f var x $. v33h69.2 $f var p $. $d p x $. ax-ac $a |- T. |= ( ! \ p : ( al -> bool ) . ( ! \ x : al . [ ( p : ( al -> bool ) x : al ) ==> ( p : ( al -> bool ) ( @ p : ( al -> bool ) ) ) ] ) ) $. $}
${ $v f $. v33h70.0 $f var f $. ax-inf $a |- T. |= ( ? \ f : ( ind -> ind ) . [ ( 1-1 f : ( ind -> ind ) ) /\ ( ~ ( onto f : ( ind -> ind ) ) ) ] ) $. $}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.0.v0 $f term v33v0 $.
record.0.v1 $f term v33v1 $.
record.0.v2 $f var v33v2 $.
record.0.v3 $f term v33v3 $.
record.0.h0 $e |- v33v1 : bool $.
record.0.h1 $e |- ( v33v3 , v33v0 ) : bool $.
record.0 $p |- ( v33v0 , ( v33v1 , [ F. = ( ! \ v33v2 : bool . v33v2 : bool ) ] ) ) : bool $=
  record.0.v0 record.0.v1 tfal tal hb record.0.v2 hb record.0.v2 tv kl kc ke kbr kct record.0.v3 record.0.v0 record.0.h1 ax-wctr record.0.v1 tfal tal hb
  record.0.v2 hb record.0.v2 tv kl kc ke kbr record.0.h0 tfal tal hb record.0.v2 hb record.0.v2 tv kl kc ke kbr kt record.0.v2
  df-fal ax-cb2 ax-wct ax-wct
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.1.v0 $f var v33v0 $.
record.1.v1 $f type v33v1 $.
record.1.v2 $f term v33v2 $.
record.1.v3 $f term v33v3 $.
record.1.v4 $f type v33v4 $.
record.1.h0 $e |- v33v2 : v33v4 $.
record.1.h1 $e |- v33v3 : v33v1 $.
record.1 $p |- ( \ v33v0 : v33v1 . v33v2 v33v3 ) : v33v4 $=
  record.1.v1 record.1.v4 record.1.v1 record.1.v0 record.1.v2 kl record.1.v3 record.1.v1 record.1.v4 record.1.v0 record.1.v2 record.1.h0 ax-wl record.1.h1 ax-wc
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.2.v0 $f term v33v0 $.
record.2.v1 $f var v33v1 $.
record.2.v2 $f type v33v2 $.
record.2.v3 $f type v33v3 $.
record.2.h0 $e |- v33v0 : ( v33v2 -> v33v3 ) $.
record.2 $p |- ( v33v0 v33v1 : v33v2 ) : v33v3 $=
  record.2.v2 record.2.v3 record.2.v0 record.2.v2 record.2.v1 tv record.2.h0 record.2.v2 record.2.v1 ax-wv ax-wc
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.3.v0 $f var v33v0 $.
record.3.v1 $f type v33v1 $.
record.3.v2 $f var v33v2 $.
record.3.v3 $f type v33v3 $.
record.3.v4 $f term v33v4 $.
record.3.v5 $f var v33v5 $.
record.3.v6 $f type v33v6 $.
record.3.v7 $f term v33v7 $.
record.3.v8 $f var v33v8 $.
record.3.v9 $f type v33v9 $.
record.3.v10 $f var v33v10 $.
record.3.v11 $f var v33v11 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v10 v33v8 $.
record.3.h0 $e |- v33v4 : ( v33v6 -> v33v1 ) $.
record.3.h1 $e |- ( ( = v33v2 : ( ( v33v3 -> bool ) -> v33v3 ) ) @ ) : bool $.
record.3.h2 $e |- ( v33v7 , ( ( = = ) = ) ) : bool $.
record.3 $p |- ( \ v33v0 : v33v1 . ( ( ( = = ) = ) , ( ( = v33v2 : ( ( v33v3 -> bool ) -> v33v3 ) ) @ ) ) ( v33v4 v33v5 : v33v6 ) ) : bool $=
  tal record.3.v9 hb ht record.3.v8 record.3.v9 hb ht record.3.v8 tv record.3.v9 record.3.v10 kt kl ke kbr kl ke kbr record.3.v1 record.3.v0 ke
  ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2 tv kc tat kc kct kl record.3.v4 record.3.v6 record.3.v5 tv kc
  kc record.3.v1 record.3.v0 ke ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2 tv kc tat kc kct kl record.3.v4
  record.3.v6 record.3.v5 tv kc kc kt tal record.3.v9 hb ht record.3.v8 record.3.v9 hb ht record.3.v8 tv record.3.v9 record.3.v10 kt kl ke kbr
  kl ke kbr record.3.v1 record.3.v0 ke ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2 tv kc tat kc kct
  kl record.3.v4 record.3.v6 record.3.v5 tv kc kc record.3.v0 record.3.v1 ke ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2 tv
  kc tat kc kct record.3.v4 record.3.v6 record.3.v5 tv kc hb ke ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2
  tv kc tat kc ke ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2 tv kc tat kc tfal tal
  hb record.3.v11 hb record.3.v11 tv kl kc ke kbr kct ke ke kc ke kc ke record.3.v3 hb ht record.3.v3 ht record.3.v2
  tv kc tat kc record.3.v11 record.3.v7 record.3.h1 record.3.h2 record.0 ax-wctl record.3.h1 ax-wct record.3.v4 record.3.v5 record.3.v6 record.3.v1 record.3.h0 record.2 record.1 ax-trud record.3.v9 record.3.v10
  record.3.v8 df-al ax-syl ax-cb1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.4.v0 $f var v33v0 $.
record.4.v1 $f type v33v1 $.
record.4.v2 $f var v33v2 $.
record.4.v3 $f type v33v3 $.
record.4.v4 $f term v33v4 $.
record.4.v5 $f var v33v5 $.
record.4.v6 $f type v33v6 $.
record.4.v7 $f term v33v7 $.
record.4.v8 $f var v33v8 $.
record.4.v9 $f type v33v9 $.
record.4.v10 $f var v33v10 $.
record.4.v11 $f var v33v11 $.
$d v33v3 v33v0 $.
$d v33v2 v33v0 $.
$d v33v10 v33v8 $.
record.4.h0 $e |- v33v4 : ( v33v6 -> v33v1 ) $.
record.4.h1 $e |- ( ( = v33v2 : ( ( v33v3 -> bool ) -> v33v3 ) ) @ ) : bool $.
record.4.h2 $e |- ( v33v7 , ( ( = = ) = ) ) : bool $.
record.4 $p |- ( \ v33v0 : v33v1 . ( ( ( = = ) = ) , ( ( = v33v2 : ( ( v33v3 -> bool ) -> v33v3 ) ) @ ) ) ( v33v4 v33v5 : v33v6 ) ) : bool $=
  tal record.4.v9 hb ht record.4.v8 record.4.v9 hb ht record.4.v8 tv record.4.v9 record.4.v10 kt kl ke kbr kl ke kbr record.4.v1 record.4.v0 ke
  ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht record.4.v2 tv kc tat kc kct kl record.4.v4 record.4.v6 record.4.v5 tv kc
  kc record.4.v1 record.4.v0 ke ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht record.4.v2 tv kc tat kc kct kl record.4.v4
  record.4.v6 record.4.v5 tv kc kc kt tal record.4.v9 hb ht record.4.v8 record.4.v9 hb ht record.4.v8 tv record.4.v9 record.4.v10 kt kl ke kbr
  kl ke kbr record.4.v1 record.4.v0 ke ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht record.4.v2 tv kc tat kc kct
  kl record.4.v4 record.4.v6 record.4.v5 tv kc kc record.4.v1 hb record.4.v1 record.4.v0 ke ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht
  record.4.v2 tv kc tat kc kct kl record.4.v4 record.4.v6 record.4.v5 tv kc record.4.v1 hb record.4.v0 ke ke kc ke kc ke record.4.v3
  hb ht record.4.v3 ht record.4.v2 tv kc tat kc kct ke ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht record.4.v2
  tv kc tat kc ke ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht record.4.v2 tv kc tat kc tfal tal
  hb record.4.v11 hb record.4.v11 tv kl kc ke kbr kct ke ke kc ke kc ke record.4.v3 hb ht record.4.v3 ht record.4.v2
  tv kc tat kc tfal tal hb record.4.v11 hb record.4.v11 tv kl kc ke kbr kct record.4.v7 ke ke kc ke kc
  record.4.h2 ax-wctr ke record.4.v3 hb ht record.4.v3 ht record.4.v2 tv kc tat kc tfal tal hb record.4.v11 hb record.4.v11 tv kl kc
  ke kbr record.4.h1 tfal tal hb record.4.v11 hb record.4.v11 tv kl kc ke kbr kt record.4.v11 df-fal ax-cb2 ax-wct ax-wct ax-wctl record.4.h1
  ax-wct ax-wl record.4.v6 record.4.v1 record.4.v4 record.4.v6 record.4.v5 tv record.4.h0 record.4.v6 record.4.v5 ax-wv ax-wc ax-wc ax-trud record.4.v9 record.4.v10 record.4.v8 df-al ax-syl ax-cb1
$.
$}
${
$v v33v0 v33v1 $.
record.5.v0 $f term v33v0 $.
record.5.v1 $f var v33v1 $.
record.5.h0 $e |- v33v0 : bool $.
record.5 $p |- ( v33v0 , v33v1 : bool ) |= v33v0 $=
  record.5.v0 hb record.5.v1 tv record.5.h0 hb record.5.v1 ax-wv ax-simpl
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.6.v0 $f var v33v0 $.
record.6.v1 $f type v33v1 $.
record.6.v2 $f term v33v2 $.
record.6.v3 $f term v33v3 $.
record.6.v4 $f term v33v4 $.
record.6.v5 $f type v33v5 $.
record.6.v6 $f type v33v6 $.
record.6.v7 $f var v33v7 $.
record.6.v8 $f term v33v8 $.
record.6.v9 $f term v33v9 $.
record.6.v10 $f var v33v10 $.
record.6.v11 $f var v33v11 $.
record.6.h0 $e |- v33v2 : ( ( ( v33v6 -> bool ) -> v33v5 ) -> bool ) $.
record.6.h1 $e |- v33v4 : v33v1 $.
record.6.h2 $e |- [ \ v33v7 : v33v6 . v33v8 = v33v3 ] : bool $.
record.6.h3 $e |- ( v33v9 , v33v8 ) : bool $.
record.6 $p |- ( \ v33v0 : v33v1 . [ v33v2 @ v33v3 ] v33v4 ) : v33v5 $=
  record.6.v0 record.6.v1 record.6.v2 record.6.v3 tat kbr record.6.v4 record.6.v5 record.6.v6 hb ht record.6.v5 ht hb ht record.6.v6 hb ht record.6.v5 record.6.v2 record.6.v3 tat
  record.6.v6 hb ht record.6.v5 ht ax-wat record.6.h0 record.6.v6 hb ht record.6.v6 record.6.v7 record.6.v8 kl record.6.v3 record.6.v6 record.6.v7 record.6.v8 kl record.6.v3 ke kbr
  hb record.6.v10 tv kct record.6.v6 hb record.6.v7 record.6.v8 record.6.v8 record.6.v6 record.6.v7 record.6.v8 kl record.6.v3 ke kbr tfal tal hb record.6.v11 hb record.6.v11
  tv kl kc ke kbr kct record.6.v8 record.6.v6 record.6.v7 record.6.v8 kl record.6.v3 ke kbr record.6.v11 record.6.v9 record.6.h2 record.6.h3 record.0 ax-wctl ax-wl record.6.v6
  record.6.v7 record.6.v8 kl record.6.v3 ke kbr record.6.v10 record.6.h2 record.5 ax-eqtypi ax-wov record.6.h1 record.1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 v33v10 v33v11 $.
record.7.v0 $f var v33v0 $.
record.7.v1 $f type v33v1 $.
record.7.v2 $f term v33v2 $.
record.7.v3 $f term v33v3 $.
record.7.v4 $f term v33v4 $.
record.7.v5 $f type v33v5 $.
record.7.v6 $f type v33v6 $.
record.7.v7 $f var v33v7 $.
record.7.v8 $f term v33v8 $.
record.7.v9 $f term v33v9 $.
record.7.v10 $f var v33v10 $.
record.7.v11 $f var v33v11 $.
record.7.h0 $e |- v33v2 : ( ( ( v33v6 -> bool ) -> v33v5 ) -> bool ) $.
record.7.h1 $e |- v33v4 : v33v1 $.
record.7.h2 $e |- [ \ v33v7 : v33v6 . v33v8 = v33v3 ] : bool $.
record.7.h3 $e |- ( v33v9 , v33v8 ) : bool $.
record.7 $p |- ( \ v33v0 : v33v1 . [ v33v2 @ v33v3 ] v33v4 ) : v33v5 $=
  record.7.v1 record.7.v5 record.7.v1 record.7.v0 record.7.v2 record.7.v3 tat kbr kl record.7.v4 record.7.v1 record.7.v5 record.7.v0 record.7.v2 record.7.v3 tat kbr record.7.v6 hb ht record.7.v5 ht
  hb ht record.7.v6 hb ht record.7.v5 record.7.v2 record.7.v3 tat record.7.v6 hb ht record.7.v5 ht ax-wat record.7.h0 record.7.v6 hb ht record.7.v6 record.7.v7 record.7.v8
  kl record.7.v3 record.7.v6 record.7.v7 record.7.v8 kl record.7.v3 ke kbr hb record.7.v10 tv kct record.7.v6 hb record.7.v7 record.7.v8 record.7.v8 record.7.v6 record.7.v7 record.7.v8 kl
  record.7.v3 ke kbr tfal tal hb record.7.v11 hb record.7.v11 tv kl kc ke kbr kct record.7.v8 record.7.v6 record.7.v7 record.7.v8 kl record.7.v3 ke
  kbr tfal tal hb record.7.v11 hb record.7.v11 tv kl kc ke kbr kct record.7.v9 record.7.v8 record.7.h3 ax-wctr record.7.v6 record.7.v7 record.7.v8 kl record.7.v3
  ke kbr tfal tal hb record.7.v11 hb record.7.v11 tv kl kc ke kbr record.7.h2 tfal tal hb record.7.v11 hb record.7.v11 tv kl
  kc ke kbr kt record.7.v11 df-fal ax-cb2 ax-wct ax-wct ax-wctl ax-wl record.7.v6 record.7.v7 record.7.v8 kl record.7.v3 ke kbr hb record.7.v10 tv record.7.h2
  hb record.7.v10 ax-wv ax-simpl ax-eqtypi ax-wov ax-wl record.7.h1 ax-wc
$.
$}
