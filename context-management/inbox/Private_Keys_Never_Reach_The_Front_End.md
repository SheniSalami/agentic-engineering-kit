# Private Keys Never Reach The Front End
> The front-end settings file holds only public values; every private key lives in the server settings and in hosted secrets.

Any value in the front-end settings goes into the browser, and anyone can read it there. With a Vite app, every line that starts with VITE_ is public. So the front-end file holds only the values that are public by design, such as the database's public URL and its public (anon) key.

Private keys (the database secret, the database password, every AI provider key, the email key, the hosting key) go in the top-level settings file on the server, and in the host's secret store when deployed. They are never committed. The kit's key guard refuses a commit that holds one.

Source: Sheni Salami and a lead agent, a client app build, 9 December 2026
Trust: `source kept by the author, not public`
Related: [[One_Module_Per_Outside_Service]], [[Shared_Files_Belong_To_The_Harness_Not_The_Builder]], [[safe_building_moc]]
Tags: secrets, env, security
