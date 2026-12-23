# One Module Per Outside Service
> Queues, file storage, email and every AI call each sit behind one small module.

Put queues, file storage, email and AI calls behind one small module each. A new provider then changes one file, not the whole app.

It also keeps small changes small: letting a customer bring their own AI key, or moving to a cheaper model, touches one module.

Source: Sheni Salami and a lead agent, a client app build, 9 December 2026
Trust: `source kept by the author, not public`
Related: [[The_Database_Stays_Plain_Postgres]], [[Private_Keys_Never_Reach_The_Front_End]], [[safe_building_moc]]
Tags: portability, architecture, ai, queues, email
