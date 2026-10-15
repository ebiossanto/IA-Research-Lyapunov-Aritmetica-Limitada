import Init
#check @List.Nodup
#check @List.Nodup.length_le_card
#check @Fin.elim0
open List in
#check @List.Nodup
example (k : Nat) (l : List (Fin k)) : True := trivial