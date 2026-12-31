---------------------- MODULE ReleasePath ----------------------
VARIABLES stage, sourcesAvailable, checked
vars == <<stage, sourcesAvailable, checked>>
Init == /\ stage = "start" /\ sourcesAvailable \in BOOLEAN /\ checked = FALSE
Gate == /\ stage = "start"
        /\ stage' = IF sourcesAvailable THEN "yes" ELSE "no"
        /\ UNCHANGED <<sourcesAvailable, checked>>
Work == /\ stage = "yes" /\ stage' = "work"
        /\ UNCHANGED <<sourcesAvailable, checked>>
Check == /\ stage = "work" /\ stage' = "check"
         /\ checked' \in BOOLEAN /\ UNCHANGED sourcesAvailable
Finish == /\ stage = "check"
          /\ stage' = IF checked THEN "done" ELSE "failed"
          /\ UNCHANGED <<sourcesAvailable, checked>>
Stop == /\ stage \in {"done", "no", "failed"} /\ UNCHANGED vars
PrepareError == /\ stage = "work" /\ stage' = "no"
        /\ checked' = FALSE /\ UNCHANGED sourcesAvailable
Next == PrepareError \/ Gate \/ Work \/ Check \/ Finish \/ Stop
Prerequisite == stage \in {"yes", "work", "check", "done"} => sourcesAvailable
Completion == stage = "done" => (sourcesAvailable /\ checked)
NoFalseSuccess == stage = "failed" => ~checked
========================================================================
