---
name: safe_building_moc
read_when: you handle keys, outside services, the database host, search scale, fallbacks, or a build loop with parallel agents.
keywords: [security, keys, secrets, env, portability, postgres, vector database, fallback, build loop, shared files]
not_for: how a check is run and judged (read verification_moc).
---
# Safe Building MOC

**Keys and secrets**
- [[Private_Keys_Never_Reach_The_Front_End]]: only public values in the front end; private keys in the server file and hosted secrets, never committed

**Failing loud**
- [[A_Silent_Fallback_Is_Worse_Than_A_Crash]]: a fallback is safe only when it says out loud which path it took; check it in the health check

**Structure**
- [[One_Module_Per_Outside_Service]]: each outside service behind one small module; a new provider changes one file
- [[The_Database_Stays_Plain_Postgres]]: standard SQL and standard extensions only; no host-only features for core data
- [[No_Vector_Database_Without_A_Measured_Reason]]: no separate vector database without a measurement; grow by compute, then replicas, then split by customer

**Build loops**
- [[Harden_By_Hand_Before_You_Loop]]: until the schema and rules are hardened by hand, tests are reference only, never gates
- [[Shared_Files_Belong_To_The_Harness_Not_The_Builder]]: each task owns its files; shared files are joined by the harness after the merge, never by a builder

Back to [[INDEX]]
