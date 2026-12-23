# Could Not Check Is Not The Same As Found Nothing
> "I looked and found nothing" and "I never got an answer" are different results, and a system must report them differently.

Yes and no are the wrong shape for a lookup that can fail. In one automation, a dead API ended each run silently. The caller could not tell "searched and found nothing" from "never got an answer". The match failures were hidden for days, because a silent failure and a true "no" wrote the same log line.

So carry a third state on purpose: "could not check". A true "no match" says it checked. A lookup that did not run says so, with a warning. If zero sources were searched (for example, a typo in the source name), the "no match" means nothing and must not be reported as a real answer.

A false "no" that you can see becomes a bug report. A false "no" that looks the same as an outage is a wrong answer with a clean log, and it stays wrong until someone has a reason to look.

Source: Sheni Salami, rebuild of a name-matching tool, 26 August 2026
Trust: `source kept by the author, not public`
Related: [[A_Silent_Fallback_Is_Worse_Than_A_Crash]], [[A_Wrong_Answer_That_Looks_Right_Leaves_No_Trace]], [[An_Eval_Has_Three_Exits_And_Doubt_Goes_Toward_Red]], [[verification_moc]]
Tags: availability, silent-failure, error-handling, evals
