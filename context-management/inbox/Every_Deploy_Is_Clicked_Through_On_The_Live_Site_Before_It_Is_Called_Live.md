# Every Deploy Is Clicked Through On The Live Site Before It Is Called Live
> After every deploy, click through the real site as a made-up test user, at 390 px and 1280 px, with saves, and keep the evidence; no deploy is called live without it.

After every deploy to the live site, the lead clicks through the real site as the made-up test user. Use phone width (390 px) and desktop width (1280 px). Cover every main path of what was deployed, and press the saves. Use only a test record kept for live checks.

The evidence goes to the person: the list of each step pressed and what was seen, one screenshot per step, and the request log. The log shows that only the app's own server was called and that there was no console error.

A deploy is never reported as live without this evidence. If a step fails, roll the deploy back or switch the feature off, and tell the person.

Why: the planted faults and the checks in a copy do not show what a real user meets.

Source: Sheni Salami, a client app build, 18 December 2026 (rule J)
Trust: `source kept by the author, not public`
Related: [[A_Green_Maximum_Check_Is_Committed_Merged_And_Closed]], [[QA_Tests_As_The_Client]], [[QA_Runs_In_A_Fresh_Context_That_Never_Saw_The_Build]], [[verification_moc]], [[check_rules_moc]]
Tags: verification, deploy, live, click-through, evidence
