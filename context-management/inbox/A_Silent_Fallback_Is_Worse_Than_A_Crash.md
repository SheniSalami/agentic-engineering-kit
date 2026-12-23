# A Silent Fallback Is Worse Than A Crash
> A part that quietly switches to a weaker mode moves the failure to the worst moment; make every fallback say which path it took.

A missing database driver is a two-minute problem at start-up and a disaster a week later. The easy design is a quiet fallback: if Postgres cannot be reached, use a local file database and carry on. The service starts, the health check passes, the first runs work, and the deploy looks good.

What you built is a system that is wrong and looks right. Data goes to a disk that the next deploy deletes, and nothing says so. The failure was not stopped. It was moved from the deploy, where you were watching, to a day later, in the middle of real work.

Do not delete the fallback; fallbacks are often correct. Make the part say which path it took, out loud, at start-up, in one line. Where it matters, check the expected path in the health check, so the wrong path fails the deploy.

A fallback is safe only when it announces itself.

Source: Sheni Salami, an agent deployment, 24 August 2026
Trust: `source kept by the author, not public`
Related: [[Could_Not_Check_Is_Not_The_Same_As_Found_Nothing]], [[A_Wrong_Answer_That_Looks_Right_Leaves_No_Trace]], [[The_Harness_Is_Everything_Around_The_Model]], [[safe_building_moc]]
Tags: reliability, fail-loud, fallbacks, deployment
