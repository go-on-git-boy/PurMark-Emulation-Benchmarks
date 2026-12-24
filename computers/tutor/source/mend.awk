# mend.awk : the compiler counts a byte in the upper half of a register with AI and then asks the whole register for zero, although the lower half may hold anything. This looks at the byte alone
{ if (($1=="jeq"||$1=="jne")&&r!="") print "\tmovb " r ", " r; r=""; print; if ($1=="ai"&&($3==">FF00"||$3==">100"||$3==">0100")) { r=$2; sub(",","",r) } }
