import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {PGlite} from "@electric-sql/pglite";
const db=new PGlite();
try {
 await db.exec(`create role anon; create role authenticated; create schema auth;
 create function auth.uid() returns uuid language sql stable as $$ select current_setting('request.jwt.claim.sub',true)::uuid $$;
 grant usage on schema auth to authenticated;`);
 await db.exec(await readFile(new URL("../supabase/001_reviews.sql",import.meta.url),"utf8"));
 await db.exec("set role anon");
 await assert.rejects(db.query("select * from public.scans"));
 await db.exec("reset role; set role authenticated; set request.jwt.claim.sub='11111111-1111-4111-8111-111111111111'");
 const {rows:[{id}]}=await db.query("select enqueue_scan('fixture','promosi',0.7,'baseline_publik@9c60bc161f07') as id");
 await db.query("insert into manual_verifications(review_id,status,note,evidence,action) values ($1,'Tidak terbukti sebagai promosi','','','')",[id]);
 assert.equal((await db.query("select manual from manual_verifications")).rows[0].manual,"N");
 assert.equal((await db.query("select * from audit_logs")).rows.length,1);
 await db.exec("set request.jwt.claim.sub='22222222-2222-4222-8222-222222222222'");
 for(const table of ["scans","review_queue","manual_verifications","audit_logs"])assert.equal((await db.query("select * from "+table)).rows.length,0);
 await assert.rejects(db.query("insert into manual_verifications(review_id,status,note,evidence,action) values ($1,'Belum diperiksa','','','')",[id]));
 console.log("PASS: migration, anonymous access, account isolation, independent manual label and audit history.");
}finally{await db.close()}
