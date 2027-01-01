$c ' ( ) , ->0 ->1 ->2 ->3 ->4 ->5 0 1 <->1 <->3 = =< =<2 == ==0 ==1 ==2 ==3 ==4 ==5 ==OA C ^ ^3 term u3 v wff |- $.
${ $v a b $. v33h0.0 $f term a $. v33h0.1 $f term b $. wb $a wff a = b $. $}
${ $v a b $. v33h1.0 $f term a $. v33h1.1 $f term b $. wle $a wff a =< b $. $}
${ $v a b $. v33h2.0 $f term a $. v33h2.1 $f term b $. wc $a wff a C b $. $}
${ $v a $. v33h3.0 $f term a $. wn $a term a ' $. $}
${ $v a b $. v33h4.0 $f term a $. v33h4.1 $f term b $. tb $a term ( a == b ) $. $}
${ $v a b $. v33h5.0 $f term a $. v33h5.1 $f term b $. wo $a term ( a v b ) $. $}
${ $v a b $. v33h6.0 $f term a $. v33h6.1 $f term b $. wa $a term ( a ^ b ) $. $}
${ wt $a term 1 $. $}
${ wf $a term 0 $. $}
${ $v a b $. v33h9.0 $f term a $. v33h9.1 $f term b $. wle2 $a term ( a =<2 b ) $. $}
${ $v a b $. v33h10.0 $f term a $. v33h10.1 $f term b $. wi0 $a term ( a ->0 b ) $. $}
${ $v a b $. v33h11.0 $f term a $. v33h11.1 $f term b $. wi1 $a term ( a ->1 b ) $. $}
${ $v a b $. v33h12.0 $f term a $. v33h12.1 $f term b $. wi2 $a term ( a ->2 b ) $. $}
${ $v a b $. v33h13.0 $f term a $. v33h13.1 $f term b $. wi3 $a term ( a ->3 b ) $. $}
${ $v a b $. v33h14.0 $f term a $. v33h14.1 $f term b $. wi4 $a term ( a ->4 b ) $. $}
${ $v a b $. v33h15.0 $f term a $. v33h15.1 $f term b $. wi5 $a term ( a ->5 b ) $. $}
${ $v a b $. v33h16.0 $f term a $. v33h16.1 $f term b $. wid0 $a term ( a ==0 b ) $. $}
${ $v a b $. v33h17.0 $f term a $. v33h17.1 $f term b $. wid1 $a term ( a ==1 b ) $. $}
${ $v a b $. v33h18.0 $f term a $. v33h18.1 $f term b $. wid2 $a term ( a ==2 b ) $. $}
${ $v a b $. v33h19.0 $f term a $. v33h19.1 $f term b $. wid3 $a term ( a ==3 b ) $. $}
${ $v a b $. v33h20.0 $f term a $. v33h20.1 $f term b $. wid4 $a term ( a ==4 b ) $. $}
${ $v a b $. v33h21.0 $f term a $. v33h21.1 $f term b $. wid5 $a term ( a ==5 b ) $. $}
${ $v a b $. v33h22.0 $f term a $. v33h22.1 $f term b $. wb3 $a term ( a <->3 b ) $. $}
${ $v a b $. v33h23.0 $f term a $. v33h23.1 $f term b $. wb1 $a term ( a <->1 b ) $. $}
${ $v a b $. v33h24.0 $f term a $. v33h24.1 $f term b $. wo3 $a term ( a u3 b ) $. $}
${ $v a b $. v33h25.0 $f term a $. v33h25.1 $f term b $. wan3 $a term ( a ^3 b ) $. $}
${ $v a b c $. v33h26.0 $f term a $. v33h26.1 $f term b $. v33h26.2 $f term c $. wid3oa $a term ( a == c ==OA b ) $. $}
${ $v a b c d $. v33h27.0 $f term a $. v33h27.1 $f term b $. v33h27.2 $f term c $. v33h27.3 $f term d $. wid4oa $a term ( a == c , d ==OA b ) $. $}
${ $v a b $. v33h28.0 $f term a $. v33h28.1 $f term b $. wcmtr $a term C ( a , b ) $. $}
${ $v a $. v33h29.0 $f term a $. ax-a1 $a |- a = a ' ' $. $}
${ $v a b $. v33h30.0 $f term a $. v33h30.1 $f term b $. ax-a2 $a |- ( a v b ) = ( b v a ) $. $}
${ $v a b c $. v33h31.0 $f term a $. v33h31.1 $f term b $. v33h31.2 $f term c $. ax-a3 $a |- ( ( a v b ) v c ) = ( a v ( b v c ) ) $. $}
${ $v a b $. v33h32.0 $f term a $. v33h32.1 $f term b $. ax-a4 $a |- ( a v ( b v b ' ) ) = ( b v b ' ) $. $}
${ $v a b $. v33h33.0 $f term a $. v33h33.1 $f term b $. ax-a5 $a |- ( a v ( a ' v b ) ' ) = a $. $}
${ $v a b $. v33h34.0 $f term a $. v33h34.1 $f term b $. v33h34.2 $e |- a = b $. ax-r1 $a |- b = a $. $}
${ $v a b c $. v33h35.0 $f term a $. v33h35.1 $f term b $. v33h35.2 $f term c $. v33h35.3 $e |- a = b $. v33h35.4 $e |- b = c $. ax-r2 $a |- a = c $. $}
${ $v a b $. v33h36.0 $f term a $. v33h36.1 $f term b $. v33h36.2 $e |- a = b $. ax-r4 $a |- a ' = b ' $. $}
${ $v a b c $. v33h37.0 $f term a $. v33h37.1 $f term b $. v33h37.2 $f term c $. v33h37.3 $e |- a = b $. ax-r5 $a |- ( a v c ) = ( b v c ) $. $}
${ $v a b $. v33h38.0 $f term a $. v33h38.1 $f term b $. df-b $a |- ( a == b ) = ( ( a ' v b ' ) ' v ( a v b ) ' ) $. $}
${ $v a b $. v33h39.0 $f term a $. v33h39.1 $f term b $. df-a $a |- ( a ^ b ) = ( a ' v b ' ) ' $. $}
${ $v a $. v33h40.0 $f term a $. df-t $a |- 1 = ( a v a ' ) $. $}
${ df-f $a |- 0 = 1 ' $. $}
${ $v a b $. v33h42.0 $f term a $. v33h42.1 $f term b $. df-i0 $a |- ( a ->0 b ) = ( a ' v b ) $. $}
${ $v a b $. v33h43.0 $f term a $. v33h43.1 $f term b $. df-i1 $a |- ( a ->1 b ) = ( a ' v ( a ^ b ) ) $. $}
${ $v a b $. v33h44.0 $f term a $. v33h44.1 $f term b $. df-i2 $a |- ( a ->2 b ) = ( b v ( a ' ^ b ' ) ) $. $}
${ $v a b $. v33h45.0 $f term a $. v33h45.1 $f term b $. df-i3 $a |- ( a ->3 b ) = ( ( ( a ' ^ b ) v ( a ' ^ b ' ) ) v ( a ^ ( a ' v b ) ) ) $. $}
${ $v a b $. v33h46.0 $f term a $. v33h46.1 $f term b $. df-i4 $a |- ( a ->4 b ) = ( ( ( a ^ b ) v ( a ' ^ b ) ) v ( ( a ' v b ) ^ b ' ) ) $. $}
${ $v a b $. v33h47.0 $f term a $. v33h47.1 $f term b $. df-i5 $a |- ( a ->5 b ) = ( ( ( a ^ b ) v ( a ' ^ b ) ) v ( a ' ^ b ' ) ) $. $}
${ $v a b $. v33h48.0 $f term a $. v33h48.1 $f term b $. df-id0 $a |- ( a ==0 b ) = ( ( a ' v b ) ^ ( b ' v a ) ) $. $}
${ $v a b $. v33h49.0 $f term a $. v33h49.1 $f term b $. df-id1 $a |- ( a ==1 b ) = ( ( a v b ' ) ^ ( a ' v ( a ^ b ) ) ) $. $}
${ $v a b $. v33h50.0 $f term a $. v33h50.1 $f term b $. df-id2 $a |- ( a ==2 b ) = ( ( a v b ' ) ^ ( b v ( a ' ^ b ' ) ) ) $. $}
${ $v a b $. v33h51.0 $f term a $. v33h51.1 $f term b $. df-id3 $a |- ( a ==3 b ) = ( ( a ' v b ) ^ ( a v ( a ' ^ b ' ) ) ) $. $}
${ $v a b $. v33h52.0 $f term a $. v33h52.1 $f term b $. df-id4 $a |- ( a ==4 b ) = ( ( a ' v b ) ^ ( b ' v ( a ^ b ) ) ) $. $}
${ $v a b $. v33h53.0 $f term a $. v33h53.1 $f term b $. df-o3 $a |- ( a u3 b ) = ( a ' ->3 ( a ' ->3 b ) ) $. $}
${ $v a b $. v33h54.0 $f term a $. v33h54.1 $f term b $. df-a3 $a |- ( a ^3 b ) = ( a ' u3 b ' ) ' $. $}
${ $v a b $. v33h55.0 $f term a $. v33h55.1 $f term b $. df-b3 $a |- ( a <->3 b ) = ( ( a ->3 b ) ^ ( b ->3 a ) ) $. $}
${ $v a b c $. v33h56.0 $f term a $. v33h56.1 $f term b $. v33h56.2 $f term c $. df-id3oa $a |- ( a == c ==OA b ) = ( ( ( a ->1 c ) ^ ( b ->1 c ) ) v ( ( a ' ->1 c ) ^ ( b ' ->1 c ) ) ) $. $}
${ $v a b c d $. v33h57.0 $f term a $. v33h57.1 $f term b $. v33h57.2 $f term c $. v33h57.3 $f term d $. df-id4oa $a |- ( a == c , d ==OA b ) = ( ( a == d ==OA b ) v ( ( a == d ==OA c ) ^ ( b == d ==OA c ) ) ) $. $}
${ $v a b $. v33h58.0 $f term a $. v33h58.1 $f term b $. df-le $a |- ( a =<2 b ) = ( ( a v b ) == b ) $. $}
${ $v a b $. v33h59.0 $f term a $. v33h59.1 $f term b $. v33h59.2 $e |- ( a v b ) = b $. df-le1 $a |- a =< b $. $}
${ $v a b $. v33h60.0 $f term a $. v33h60.1 $f term b $. v33h60.2 $e |- a =< b $. df-le2 $a |- ( a v b ) = b $. $}
${ $v a b $. v33h61.0 $f term a $. v33h61.1 $f term b $. v33h61.2 $e |- a = ( ( a ^ b ) v ( a ^ b ' ) ) $. df-c1 $a |- a C b $. $}
${ $v a b $. v33h62.0 $f term a $. v33h62.1 $f term b $. v33h62.2 $e |- a C b $. df-c2 $a |- a = ( ( a ^ b ) v ( a ^ b ' ) ) $. $}
${ $v a b $. v33h63.0 $f term a $. v33h63.1 $f term b $. df-cmtr $a |- C ( a , b ) = ( ( ( a ^ b ) v ( a ^ b ' ) ) v ( ( a ' ^ b ) v ( a ' ^ b ' ) ) ) $. $}
${ $v a b $. v33h64.0 $f term a $. v33h64.1 $f term b $. v33h64.2 $e |- ( a ' v ( a ^ b ) ) = 1 $. ax-wom $a |- ( b v ( a ' ^ b ' ) ) = 1 $. $}
${ $v a b c $. v33h65.0 $f term a $. v33h65.1 $f term b $. v33h65.2 $f term c $. v33h65.3 $e |- ( c v c ' ) = ( ( a ' v b ' ) ' v ( a v b ) ' ) $. ax-r3 $a |- a = b $. $}
${ $v a b c d e f h j k $. v33h66.0 $f term a $. v33h66.1 $f term b $. v33h66.2 $f term c $. v33h66.3 $f term d $. v33h66.4 $f term e $. v33h66.5 $f term f $. v33h66.6 $f term h $. v33h66.7 $f term j $. v33h66.8 $f term k $. v33h66.9 $e |- e = ( ( ( a ^ c ) v ( ( a ->1 d ) ^ ( c ->1 d ) ) ) ^ ( ( b ^ c ) v ( ( b ->1 d ) ^ ( c ->1 d ) ) ) ) $. v33h66.10 $e |- f = ( ( ( a ^ b ) v ( ( a ->1 d ) ^ ( b ->1 d ) ) ) v e ) $. v33h66.11 $e |- h =< ( a ->1 d ) $. v33h66.12 $e |- j =< f $. v33h66.13 $e |- k =< f $. v33h66.14 $e |- ( h ^ ( b ->1 d ) ) =< k $. ax-oadist $a |- ( h ^ ( j v k ) ) = ( ( h ^ j ) v ( h ^ k ) ) $. $}
${ $v a b c $. v33h67.0 $f term a $. v33h67.1 $f term b $. v33h67.2 $f term c $. ax-3oa $a |- ( ( a ->1 c ) ^ ( ( a ^ b ) v ( ( a ->1 c ) ^ ( b ->1 c ) ) ) ) =< ( b ->1 c ) $. $}
${ $v a b c d $. v33h68.0 $f term a $. v33h68.1 $f term b $. v33h68.2 $f term c $. v33h68.3 $f term d $. v33h68.4 $e |- a =< b ' $. v33h68.5 $e |- c =< d ' $. ax-oal4 $a |- ( ( a v b ) ^ ( c v d ) ) =< ( b v ( a ^ ( c v ( ( a v c ) ^ ( b v d ) ) ) ) ) $. $}
${ $v a b c d e f $. v33h69.0 $f term a $. v33h69.1 $f term b $. v33h69.2 $f term c $. v33h69.3 $f term d $. v33h69.4 $f term e $. v33h69.5 $f term f $. v33h69.6 $e |- a =< b ' $. v33h69.7 $e |- c =< d ' $. v33h69.8 $e |- e =< f ' $. ax-oa6 $a |- ( ( ( a v b ) ^ ( c v d ) ) ^ ( e v f ) ) =< ( b v ( a ^ ( c v ( ( ( a v c ) ^ ( b v d ) ) ^ ( ( ( a v e ) ^ ( b v f ) ) v ( ( c v e ) ^ ( d v f ) ) ) ) ) ) ) $. $}
${ $v a b c d $. v33h70.0 $f term a $. v33h70.1 $f term b $. v33h70.2 $f term c $. v33h70.3 $f term d $. ax-4oa $a |- ( ( a ->1 d ) ^ ( ( ( a ^ b ) v ( ( a ->1 d ) ^ ( b ->1 d ) ) ) v ( ( ( a ^ c ) v ( ( a ->1 d ) ^ ( c ->1 d ) ) ) ^ ( ( b ^ c ) v ( ( b ->1 d ) ^ ( c ->1 d ) ) ) ) ) ) =< ( b ->1 d ) $. $}
${ $v a b c $. v33h71.0 $f term a $. v33h71.1 $f term b $. v33h71.2 $f term c $. ax-newstateeq $a |- ( ( ( a ->1 b ) ->1 ( c ->1 b ) ) ^ ( ( a ->1 c ) ^ ( b ->1 a ) ) ) =< ( c ->1 a ) $. $}
${ $v a b $. v33h72.0 $f term a $. v33h72.1 $f term b $. df-id5 $a |- ( a ==5 b ) = ( ( a ^ b ) v ( a ' ^ b ' ) ) $. $}
${ $v a b $. v33h73.0 $f term a $. v33h73.1 $f term b $. df-b1 $a |- ( a <->1 b ) = ( ( a ->1 b ) ^ ( b ->1 a ) ) $. $}
${ $v a b $. v33h74.0 $f term a $. v33h74.1 $f term b $. ax-wdol $a |- ( ( a == b ) v ( a == b ' ) ) = 1 $. $}
${ $v a b c $. v33h75.0 $f term a $. v33h75.1 $f term b $. v33h75.2 $f term c $. ax-ml $a |- ( ( a v b ) ^ ( a v c ) ) =< ( a v ( b ^ ( a v c ) ) ) $. $}
${ $v a0 a1 a2 b0 b1 b2 $. v33h76.0 $f term a0 $. v33h76.1 $f term a1 $. v33h76.2 $f term a2 $. v33h76.3 $f term b0 $. v33h76.4 $f term b1 $. v33h76.5 $f term b2 $. v33h76.6 $e |- ( ( a0 v b0 ) ^ ( a1 v b1 ) ) =< ( a2 v b2 ) $. ax-arg $a |- ( ( a0 v a1 ) ^ ( b0 v b1 ) ) =< ( ( ( a0 v a2 ) ^ ( b0 v b2 ) ) v ( ( a1 v a2 ) ^ ( b1 v b2 ) ) ) $. $}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.0.v0 $f term v33v0 $.
record.0.v1 $f term v33v1 $.
record.0.v2 $f term v33v2 $.
record.0.v3 $f term v33v3 $.
record.0.v4 $f term v33v4 $.
record.0.h0 $e |- v33v3 = v33v4 $.
record.0.h1 $e |- v33v4 = ( v33v0 v ( v33v1 v v33v2 ) ) $.
record.0 $p |- ( ( v33v0 v v33v1 ) v v33v2 ) = v33v3 $=
  record.0.v0 record.0.v1 wo record.0.v2 wo record.0.v0 record.0.v1 record.0.v2 wo wo record.0.v3 record.0.v0 record.0.v1 record.0.v2 ax-a3 record.0.v3 record.0.v0 record.0.v1 record.0.v2 wo wo record.0.v3
  record.0.v4 record.0.v0 record.0.v1 record.0.v2 wo wo record.0.h0 record.0.h1 ax-r2 ax-r1 ax-r2
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.1.v0 $f term v33v0 $.
record.1.v1 $f term v33v1 $.
record.1.v2 $f term v33v2 $.
record.1.h0 $e |- ( v33v1 v v33v1 ' ) = v33v2 $.
record.1 $p |- ( v33v0 v ( v33v1 v v33v1 ' ) ) = v33v2 $=
  record.1.v0 record.1.v1 record.1.v1 wn wo wo record.1.v1 record.1.v1 wn wo record.1.v2 record.1.v0 record.1.v1 ax-a4 record.1.h0 ax-r2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.2.v0 $f term v33v0 $.
record.2.v1 $f term v33v1 $.
record.2.v2 $f term v33v2 $.
record.2.v3 $f term v33v3 $.
record.2.v4 $f term v33v4 $.
record.2.h0 $e |- v33v0 = v33v4 $.
record.2.h1 $e |- v33v4 = ( v33v2 v ( v33v3 v ( v33v2 v v33v3 ) ' ) ) $.
record.2 $p |- v33v0 = ( v33v1 v ( ( v33v2 v v33v3 ) v ( v33v2 v v33v3 ) ' ) ) $=
  record.2.v1 record.2.v2 record.2.v3 wo record.2.v2 record.2.v3 wo wn wo wo record.2.v0 record.2.v1 record.2.v2 record.2.v3 wo record.2.v0 record.2.v2 record.2.v3 record.2.v2 record.2.v3 wo wn
  record.2.v0 record.2.v4 record.2.h0 record.2.h1 record.0 record.1 ax-r1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.3.v0 $f term v33v0 $.
record.3.v1 $f term v33v1 $.
record.3.v2 $f term v33v2 $.
record.3.v3 $f term v33v3 $.
record.3.v4 $f term v33v4 $.
record.3.h0 $e |- v33v0 = v33v4 $.
record.3.h1 $e |- v33v4 = ( v33v2 v ( v33v3 v ( v33v2 v v33v3 ) ' ) ) $.
record.3 $p |- v33v0 = ( v33v1 v ( ( v33v2 v v33v3 ) v ( v33v2 v v33v3 ) ' ) ) $=
  record.3.v1 record.3.v2 record.3.v3 wo record.3.v2 record.3.v3 wo wn wo wo record.3.v0 record.3.v1 record.3.v2 record.3.v3 wo record.3.v2 record.3.v3 wo wn wo wo record.3.v2
  record.3.v3 wo record.3.v2 record.3.v3 wo wn wo record.3.v0 record.3.v1 record.3.v2 record.3.v3 wo ax-a4 record.3.v2 record.3.v3 wo record.3.v2 record.3.v3 wo wn wo record.3.v2
  record.3.v3 record.3.v2 record.3.v3 wo wn wo wo record.3.v0 record.3.v2 record.3.v3 record.3.v2 record.3.v3 wo wn ax-a3 record.3.v0 record.3.v2 record.3.v3 record.3.v2 record.3.v3 wo wn
  wo wo record.3.v0 record.3.v4 record.3.v2 record.3.v3 record.3.v2 record.3.v3 wo wn wo wo record.3.h0 record.3.h1 ax-r2 ax-r1 ax-r2 ax-r2 ax-r1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 $.
record.4.v0 $f term v33v0 $.
record.4.v1 $f term v33v1 $.
record.4.v2 $f term v33v2 $.
record.4.v3 $f term v33v3 $.
record.4 $p |- ( v33v0 v v33v0 ' ) = ( ( ( ( v33v0 v v33v0 ' ) v v33v1 ) v v33v2 ) v v33v3 ) $=
  record.4.v0 record.4.v0 wn wo record.4.v1 wo record.4.v2 wo record.4.v3 wo record.4.v0 record.4.v0 wn wo record.4.v0 record.4.v0 wn wo record.4.v1 wo record.4.v2 wo
  record.4.v3 wo record.4.v0 record.4.v0 wn wo record.4.v1 wo record.4.v2 record.4.v3 wo wo record.4.v0 record.4.v0 wn wo record.4.v0 record.4.v0 wn wo record.4.v1 wo
  record.4.v2 record.4.v3 ax-a3 record.4.v0 record.4.v0 wn wo record.4.v1 wo record.4.v2 record.4.v3 wo wo record.4.v0 record.4.v0 wn wo record.4.v1 record.4.v2 record.4.v3 wo wo
  wo record.4.v0 record.4.v0 wn wo record.4.v0 record.4.v0 wn wo record.4.v1 record.4.v2 record.4.v3 wo ax-a3 record.4.v0 record.4.v0 wn wo record.4.v1 record.4.v2 record.4.v3 wo
  wo wo record.4.v1 record.4.v2 record.4.v3 wo wo record.4.v0 record.4.v0 wn wo wo record.4.v0 record.4.v0 wn wo record.4.v0 record.4.v0 wn wo record.4.v1 record.4.v2
  record.4.v3 wo wo ax-a2 record.4.v1 record.4.v2 record.4.v3 wo wo record.4.v0 ax-a4 ax-r2 ax-r2 ax-r2 ax-r1
$.
$}
${
$v v33v0 v33v1 $.
record.5.v0 $f term v33v0 $.
record.5.v1 $f term v33v1 $.
record.5.h0 $e |- v33v0 = v33v1 $.
record.5 $p |- v33v0 = v33v1 ' ' $=
  record.5.v0 record.5.v1 record.5.v1 wn wn record.5.h0 record.5.v1 ax-a1 ax-r2
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.6.v0 $f term v33v0 $.
record.6.v1 $f term v33v1 $.
record.6.v2 $f term v33v2 $.
record.6 $p |- ( ( v33v0 v ( v33v1 v v33v1 ' ) ) v v33v2 ) = ( ( v33v1 v v33v1 ' ) v v33v2 ) $=
  record.6.v0 record.6.v1 record.6.v1 wn wo wo record.6.v1 record.6.v1 wn wo record.6.v2 record.6.v0 record.6.v1 ax-a4 ax-r5
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.7.v0 $f term v33v0 $.
record.7.v1 $f term v33v1 $.
record.7.v2 $f term v33v2 $.
record.7 $p |- ( v33v0 v v33v0 ' ) = ( ( v33v0 v v33v0 ' ) v v33v1 ) ' ' $=
  record.7.v0 record.7.v0 wn wo record.7.v0 record.7.v0 wn wo record.7.v1 wo record.7.v0 record.7.v0 wn wo record.7.v0 record.7.v0 wn wo record.7.v2 wo record.7.v0 record.7.v0
  wn wo wo record.7.v1 wo record.7.v0 record.7.v0 wn wo record.7.v1 wo record.7.v0 record.7.v2 record.7.v0 record.7.v0 wn wo record.7.v1 record.4 record.7.v0 record.7.v0 wn
  wo record.7.v2 wo record.7.v0 record.7.v1 record.6 ax-r2 record.5
$.
$}
${
$v v33v0 v33v1 v33v2 $.
record.8.v0 $f term v33v0 $.
record.8.v1 $f term v33v1 $.
record.8.v2 $f term v33v2 $.
record.8 $p |- ( v33v0 v v33v0 ' ) = ( ( v33v0 v v33v0 ' ) v v33v1 ) ' ' $=
  record.8.v0 record.8.v0 wn wo record.8.v0 record.8.v0 wn wo record.8.v1 wo record.8.v0 record.8.v0 wn wo record.8.v1 wo wn wn record.8.v0 record.8.v0 wn wo
  record.8.v0 record.8.v0 wn wo record.8.v2 wo record.8.v0 record.8.v0 wn wo wo record.8.v1 wo record.8.v0 record.8.v0 wn wo record.8.v1 wo record.8.v0 record.8.v0 wn
  wo record.8.v2 wo record.8.v0 record.8.v0 wn wo wo record.8.v1 wo record.8.v0 record.8.v0 wn wo record.8.v0 record.8.v0 wn wo record.8.v2 wo record.8.v0 record.8.v0
  wn wo wo record.8.v1 wo record.8.v0 record.8.v0 wn wo record.8.v2 wo record.8.v0 record.8.v0 wn wo record.8.v1 wo wo record.8.v0 record.8.v0 wn wo
  record.8.v0 record.8.v0 wn wo record.8.v2 wo record.8.v0 record.8.v0 wn wo record.8.v1 ax-a3 record.8.v0 record.8.v0 wn wo record.8.v2 wo record.8.v0 record.8.v0 wn wo
  record.8.v1 wo wo record.8.v0 record.8.v0 wn wo record.8.v2 record.8.v0 record.8.v0 wn wo record.8.v1 wo wo wo record.8.v0 record.8.v0 wn wo record.8.v0 record.8.v0
  wn wo record.8.v2 record.8.v0 record.8.v0 wn wo record.8.v1 wo ax-a3 record.8.v0 record.8.v0 wn wo record.8.v2 record.8.v0 record.8.v0 wn wo record.8.v1 wo wo
  wo record.8.v2 record.8.v0 record.8.v0 wn wo record.8.v1 wo wo record.8.v0 record.8.v0 wn wo wo record.8.v0 record.8.v0 wn wo record.8.v0 record.8.v0 wn wo
  record.8.v2 record.8.v0 record.8.v0 wn wo record.8.v1 wo wo ax-a2 record.8.v2 record.8.v0 record.8.v0 wn wo record.8.v1 wo wo record.8.v0 ax-a4 ax-r2 ax-r2 ax-r2
  ax-r1 record.8.v0 record.8.v0 wn wo record.8.v2 wo record.8.v0 record.8.v0 wn wo wo record.8.v0 record.8.v0 wn wo record.8.v1 record.8.v0 record.8.v0 wn wo record.8.v2
  wo record.8.v0 ax-a4 ax-r5 ax-r2 record.8.v0 record.8.v0 wn wo record.8.v1 wo ax-a1 ax-r2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 $.
record.9.v0 $f term v33v0 $.
record.9.v1 $f term v33v1 $.
record.9.v2 $f term v33v2 $.
record.9.v3 $f term v33v3 $.
record.9.v4 $f term v33v4 $.
record.9.v5 $f term v33v5 $.
record.9.h0 $e |- v33v5 = ( v33v0 v v33v0 ' ) $.
record.9 $p |- ( ( ( ( ( v33v0 v v33v0 ' ) v v33v1 ) v v33v2 ) v v33v3 ) v v33v4 ) = v33v5 $=
  record.9.v0 record.9.v0 wn wo record.9.v1 wo record.9.v2 wo record.9.v3 record.9.v4 record.9.v5 record.9.v0 record.9.v0 wn wo record.9.h0 record.9.v0 record.9.v1 record.9.v2 record.9.v3 record.9.v4 wo
  record.4 record.0
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.10.v0 $f term v33v0 $.
record.10.v1 $f term v33v1 $.
record.10.v2 $f term v33v2 $.
record.10.v3 $f term v33v3 $.
record.10.v4 $f term v33v4 $.
record.10.v5 $f term v33v5 $.
record.10.v6 $f term v33v6 $.
record.10.v7 $f term v33v7 $.
record.10.v8 $f term v33v8 $.
record.10.v9 $f term v33v9 $.
record.10.h0 $e |- ( ( ( ( v33v0 ^ v33v1 ) v ( v33v0 ' ^ v33v1 ' ) ) ' v ( ( v33v2 == v33v3 ==OA v33v4 ) v v33v5 ) ' ) ' v ( ( ( v33v0 ^ v33v1 ) v ( v33v0 ' ^ v33v1 ' ) ) v ( ( v33v2 == v33v3 ==OA v33v4 ) v v33v5 ) ) ' ) = ( v33v6 v v33v6 ' ) $.
record.10 $p |- ( v33v0 ==5 v33v1 ) = ( ( ( ( v33v2 ->1 v33v3 ) ^ ( v33v4 ->1 v33v3 ) ) v ( ( v33v2 ' ->1 v33v3 ) ^ ( v33v4 ' ->1 v33v3 ) ) ) v v33v5 ) $=
  record.10.v0 record.10.v1 wid5 record.10.v2 record.10.v4 record.10.v3 wid3oa record.10.v5 wo record.10.v2 record.10.v3 wi1 record.10.v4 record.10.v3 wi1 wa record.10.v2 wn record.10.v3 wi1 record.10.v4 wn
  record.10.v3 wi1 wa wo record.10.v5 wo record.10.v0 record.10.v1 wid5 record.10.v0 record.10.v1 wa record.10.v0 wn record.10.v1 wn wa wo record.10.v2 record.10.v4 record.10.v3 wid3oa
  record.10.v5 wo record.10.v0 record.10.v1 df-id5 record.10.v0 record.10.v1 wa record.10.v0 wn record.10.v1 wn wa wo record.10.v2 record.10.v4 record.10.v3 wid3oa record.10.v5 wo record.10.v6 record.10.v6
  wn wo record.10.v7 wo record.10.v8 wo record.10.v9 wo record.10.v6 record.10.v7 record.10.v8 record.10.v9 record.10.v6 record.10.v6 wn wo record.10.v7 wo record.10.v8 wo record.10.v9 wo
  wn record.10.v0 record.10.v1 wa record.10.v0 wn record.10.v1 wn wa wo wn record.10.v2 record.10.v4 record.10.v3 wid3oa record.10.v5 wo wn wo wn record.10.v0 record.10.v1
  wa record.10.v0 wn record.10.v1 wn wa wo record.10.v2 record.10.v4 record.10.v3 wid3oa record.10.v5 wo wo wn wo record.10.h0 record.9 ax-r3 ax-r2 record.10.v2 record.10.v4
  record.10.v3 wid3oa record.10.v2 record.10.v3 wi1 record.10.v4 record.10.v3 wi1 wa record.10.v2 wn record.10.v3 wi1 record.10.v4 wn record.10.v3 wi1 wa wo record.10.v5 record.10.v2 record.10.v4
  record.10.v3 df-id3oa ax-r5 ax-r2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 v33v5 v33v6 v33v7 v33v8 v33v9 $.
record.11.v0 $f term v33v0 $.
record.11.v1 $f term v33v1 $.
record.11.v2 $f term v33v2 $.
record.11.v3 $f term v33v3 $.
record.11.v4 $f term v33v4 $.
record.11.v5 $f term v33v5 $.
record.11.v6 $f term v33v6 $.
record.11.v7 $f term v33v7 $.
record.11.v8 $f term v33v8 $.
record.11.v9 $f term v33v9 $.
record.11.h0 $e |- ( ( ( ( v33v0 ^ v33v1 ) v ( v33v0 ' ^ v33v1 ' ) ) ' v ( ( v33v2 == v33v3 ==OA v33v4 ) v v33v5 ) ' ) ' v ( ( ( v33v0 ^ v33v1 ) v ( v33v0 ' ^ v33v1 ' ) ) v ( ( v33v2 == v33v3 ==OA v33v4 ) v v33v5 ) ) ' ) = ( v33v6 v v33v6 ' ) $.
record.11 $p |- ( v33v0 ==5 v33v1 ) = ( ( ( ( v33v2 ->1 v33v3 ) ^ ( v33v4 ->1 v33v3 ) ) v ( ( v33v2 ' ->1 v33v3 ) ^ ( v33v4 ' ->1 v33v3 ) ) ) v v33v5 ) $=
  record.11.v0 record.11.v1 wid5 record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v5 wo record.11.v2 record.11.v3 wi1 record.11.v4 record.11.v3 wi1 wa record.11.v2 wn record.11.v3 wi1 record.11.v4 wn
  record.11.v3 wi1 wa wo record.11.v5 wo record.11.v0 record.11.v1 wid5 record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn wa wo record.11.v2 record.11.v4 record.11.v3 wid3oa
  record.11.v5 wo record.11.v0 record.11.v1 df-id5 record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn wa wo record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v5 wo record.11.v6 record.11.v6
  wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo record.11.v6 record.11.v6 wn wo
  record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7
  wo record.11.v8 wo record.11.v9 wo wn wo wo record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn wa wo wn record.11.v2 record.11.v4 record.11.v3 wid3oa
  record.11.v5 wo wn wo wn record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn wa wo record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v5 wo wo wn
  wo record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn ax-a3
  record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn wa wo wn record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v5 wo wn wo wn record.11.v0 record.11.v1 wa
  record.11.v0 wn record.11.v1 wn wa wo record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v5 wo wo wn wo record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8
  wo record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn
  wa wo wn record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v5 wo wn wo wn record.11.v0 record.11.v1 wa record.11.v0 wn record.11.v1 wn wa wo record.11.v2
  record.11.v4 record.11.v3 wid3oa record.11.v5 wo wo wn wo record.11.v6 record.11.v6 wn wo record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 record.11.v6
  record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo record.11.h0 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9
  record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo record.11.v6 record.11.v6 wn wo record.11.v6 record.11.v6 wn wo record.11.v7
  wo record.11.v8 wo record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo record.11.v6 record.11.v6 wn wo record.11.v7
  wo record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo wo record.11.v6 record.11.v6 wn wo record.11.v6
  record.11.v6 wn wo record.11.v7 wo record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo ax-a3 record.11.v6 record.11.v6
  wn wo record.11.v7 wo record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo wo record.11.v6 record.11.v6
  wn wo record.11.v7 record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo wo wo record.11.v6 record.11.v6
  wn wo record.11.v6 record.11.v6 wn wo record.11.v7 record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo
  ax-a3 record.11.v6 record.11.v6 wn wo record.11.v7 record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo wo
  wo record.11.v7 record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo wo record.11.v6 record.11.v6 wn wo
  wo record.11.v6 record.11.v6 wn wo record.11.v6 record.11.v6 wn wo record.11.v7 record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo
  wn wo wo wo ax-a2 record.11.v7 record.11.v8 record.11.v9 record.11.v6 record.11.v6 wn wo record.11.v7 wo record.11.v8 wo record.11.v9 wo wn wo wo wo
  record.11.v6 ax-a4 ax-r2 ax-r2 ax-r2 ax-r1 ax-r2 ax-r1 ax-r2 ax-r3 ax-r2 record.11.v2 record.11.v4 record.11.v3 wid3oa record.11.v2 record.11.v3 wi1 record.11.v4 record.11.v3 wi1 wa
  record.11.v2 wn record.11.v3 wi1 record.11.v4 wn record.11.v3 wi1 wa wo record.11.v5 record.11.v2 record.11.v4 record.11.v3 df-id3oa ax-r5 ax-r2
$.
$}
${
$v v33v0 v33v1 $.
record.12.v0 $f term v33v0 $.
record.12.v1 $f term v33v1 $.
record.12.h0 $e |- v33v0 = v33v1 $.
record.12 $p |- v33v0 ' = v33v1 ' ' ' $=
  record.12.v0 wn record.12.v1 wn record.12.v1 wn wn wn record.12.v0 record.12.v1 record.12.h0 ax-r4 record.12.v1 wn ax-a1 ax-r2
$.
$}
${
$v v33v0 $.
record.13.v0 $f term v33v0 $.
record.13.h0 $e |- v33v0 = 0 $.
record.13 $p |- v33v0 = 1 ' $=
  record.13.v0 wf wt wn record.13.h0 df-f ax-r2
$.
$}
${
$v v33v0 $.
record.14.v0 $f term v33v0 $.
record.14 $p |- v33v0 ' ' = v33v0 $=
  record.14.v0 record.14.v0 wn wn record.14.v0 ax-a1 ax-r1
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.15.v0 $f term v33v0 $.
record.15.v1 $f term v33v1 $.
record.15.v2 $f term v33v2 $.
record.15.v3 $f term v33v3 $.
record.15.v4 $f term v33v4 $.
record.15.h0 $e |- ( ( 0 ' ' ' ' v v33v0 ' ) ' v ( 0 ' ' ' v v33v0 ) ' ) = ( v33v1 v v33v1 ' ) $.
record.15 $p |- 1 ' ' ' ' = v33v0 $=
  wt wn wn wn wn wf wn wn wn record.15.v0 wf wn wn wn wt wn wn wn wn wf wn wn
  wt wn wf wn wn wf record.14 record.13 record.12 ax-r1 wf wn wn wn record.15.v0 record.15.v1 record.15.v1 wn wo record.15.v2 wo record.15.v3
  wo record.15.v4 wo record.15.v1 record.15.v2 record.15.v3 record.15.v4 record.15.v1 record.15.v1 wn wo record.15.v2 wo record.15.v3 wo record.15.v4 wo wn wf wn wn wn
  wn record.15.v0 wn wo wn wf wn wn wn record.15.v0 wo wn wo record.15.h0 record.9 ax-r3 ax-r2
$.
$}
${
$v v33v0 v33v1 v33v2 v33v3 v33v4 $.
record.16.v0 $f term v33v0 $.
record.16.v1 $f term v33v1 $.
record.16.v2 $f term v33v2 $.
record.16.v3 $f term v33v3 $.
record.16.v4 $f term v33v4 $.
record.16.h0 $e |- ( ( 0 ' ' ' ' v v33v0 ' ) ' v ( 0 ' ' ' v v33v0 ) ' ) = ( v33v1 v v33v1 ' ) $.
record.16 $p |- 1 ' ' ' ' = v33v0 $=
  wt wn wn wn wn wf wn wn wn record.16.v0 wf wn wn wn wt wn wn wn wn wf wn wn
  wn wt wn wn wt wn wn wn wn wf wn wn wt wn wf wn wn wf wt wn wf wf
  wn wn wf ax-a1 ax-r1 df-f ax-r2 ax-r4 wt wn wn ax-a1 ax-r2 ax-r1 wf wn wn wn record.16.v0 record.16.v1 record.16.v1 wn
  wo record.16.v2 wo record.16.v3 wo record.16.v4 wo record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo record.16.v1 record.16.v1 wn wo record.16.v2
  wo record.16.v3 wo record.16.v4 wo wn wo record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo
  record.16.v3 wo record.16.v4 wo wn wo wo wf wn wn wn wn record.16.v0 wn wo wn wf wn wn wn record.16.v0 wo
  wn wo record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn
  ax-a3 wf wn wn wn wn record.16.v0 wn wo wn wf wn wn wn record.16.v0 wo wn wo record.16.v1 record.16.v1 wn wo
  record.16.v2 wo record.16.v3 wo record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo wo wf wn wn wn
  wn record.16.v0 wn wo wn wf wn wn wn record.16.v0 wo wn wo record.16.v1 record.16.v1 wn wo record.16.v1 record.16.v1 wn wo record.16.v2
  wo record.16.v3 wo record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo wo record.16.h0 record.16.v1 record.16.v1 wn wo
  record.16.v2 wo record.16.v3 wo record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo wo record.16.v1 record.16.v1 wn wo
  record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo wo
  record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo wo wo
  record.16.v1 record.16.v1 wn wo record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo
  wn wo ax-a3 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn
  wo wo wo record.16.v1 record.16.v1 wn wo record.16.v2 record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo
  wo wo wo record.16.v1 record.16.v1 wn wo record.16.v1 record.16.v1 wn wo record.16.v2 record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo
  record.16.v4 wo wn wo wo ax-a3 record.16.v1 record.16.v1 wn wo record.16.v2 record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4
  wo wn wo wo wo wo record.16.v2 record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4 wo wn wo wo
  wo record.16.v1 record.16.v1 wn wo wo record.16.v1 record.16.v1 wn wo record.16.v1 record.16.v1 wn wo record.16.v2 record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2
  wo record.16.v3 wo record.16.v4 wo wn wo wo wo ax-a2 record.16.v2 record.16.v3 record.16.v4 record.16.v1 record.16.v1 wn wo record.16.v2 wo record.16.v3 wo record.16.v4
  wo wn wo wo wo record.16.v1 ax-a4 ax-r2 ax-r2 ax-r2 ax-r1 ax-r2 ax-r1 ax-r2 ax-r3 ax-r2
$.
$}
