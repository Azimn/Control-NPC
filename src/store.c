#include "npc.h"
#include "residents.h"
#include <stdarg.h>
sqlite3 *db;
const Resident *who;
static void error(void) {
  fprintf(stderr, "SQLite: %s\n", sqlite3_errmsg(db));
  exit(2);
}
static Stmt *bind_args(const char *sql, va_list args) {
  Stmt *s = NULL;
  if (sqlite3_prepare_v2(db, sql, -1, &s, NULL) != SQLITE_OK)
    error();
  for (int i = 1; i <= sqlite3_bind_parameter_count(s); i++)
    if (sqlite3_bind_text(s, i, va_arg(args, const char *), -1,
                          SQLITE_TRANSIENT) != SQLITE_OK)
      error();
  return s;
}
#define START                                                                  \
  va_list args;                                                                \
  va_start(args, sql);                                                         \
  Stmt *s = bind_args(sql, args);                                              \
  va_end(args)
Stmt *query(const char *sql, ...) {
  START;
  return s;
}
int row(Stmt *s) {
  int rc = sqlite3_step(s);
  if (rc != SQLITE_ROW && rc != SQLITE_DONE)
    error();
  return rc == SQLITE_ROW;
}
void finish(Stmt *s) {
  if (sqlite3_finalize(s) != SQLITE_OK)
    error();
}
void run(const char *sql, ...) {
  START;
  while (row(s)) {
  }
  finish(s);
}
char *scalar(const char *sql, ...) {
  START;
  char *v = row(s) && col(s, 0) ? sqlite3_mprintf("%s", col(s, 0)) : NULL;
  finish(s);
  return v;
}
void init(void) {
  sqlite3_busy_timeout(db, 5000);
  run("pragma foreign_keys=on");
  run("begin immediate");
  run("create table if not exists frames(c text,id text primary key,after "
      "text)");
  run("create table if not exists events(id text primary key,c text,tick "
      "integer,op text,arg text,before text,after text,result text,stamp text "
      "default current_timestamp)");
  run("create trigger if not exists event_update before update on events begin "
      "select raise(abort,'immutable'); end");
  run("create trigger if not exists event_delete before delete on events begin "
      "select raise(abort,'immutable'); end");
  run("create index if not exists history on events(c)");
  run("create table if not exists states(c text primary key,data text)");
  run("create table if not exists facts(c text,k text,v text,source text "
      "references events(id))");
  run("create index if not exists topics on facts(c,k)");
  run("create index if not exists fact_sources on facts(c,source)");
  run("create table if not exists turns(c text,source text references "
      "events(id),speaker text,kind text,body text,stamp text default "
      "current_timestamp)");
  run("create index if not exists dialogue on turns(c)");
  run("create table if not exists keywords(c text,word text,source text "
      "references events(id),primary key(c,word,source))");
  for (const Resident *p = people; p->id; p++) {
    who = p;
    State s = {0, 35, 70, 55, 25, 0, p->preference, -25, 3, 1, "room", "idle"};
    char *v = snapshot(s), *id = sqlite3_mprintf("seed:%s", p->id);
    run("insert or ignore into states values(?,?)", p->id, v);
    if (sqlite3_changes(db)) {
      run("insert into events(id,c,tick,op,arg,after,result) "
          "values(?,?,0,'seed','private phrase',?,'ok')",
          id, p->id, v);
      remember(id, "private phrase", p->secret);
    }
    sqlite3_free(id);
    sqlite3_free(v);
  }
  run("commit");
}
State load(void) {
  Stmt *q = query(
      "select "
      "data->>'tick',data->>'hunger',data->>'energy',data->>'mood',data->>'"
      "social',data->>'trust',data->>'apple',data->>'compost',data->>'fruit',"
      "data->>'gift',data->>'place',data->>'activity' from states where c=?",
      who->id);
  if (!row(q))
    error();
#define N(i) sqlite3_column_int(q, i)
  State s = {N(0), N(1), N(2), N(3), N(4), N(5),
             N(6), N(7), N(8), N(9), "",   ""};
  snprintf(s.place, sizeof s.place, "%s", col(q, 10));
  snprintf(s.activity, sizeof s.activity, "%s", col(q, 11));
  finish(q);
  return s;
}
char *snapshot(State s) {
  return sqlite3_mprintf(
      "{\"tick\":%d,\"hunger\":%d,\"energy\":%d,\"mood\":%d,\"social\":%d,"
      "\"trust\":%d,\"apple\":%d,\"compost\":%d,\"fruit\":%d,\"gift\":%d,"
      "\"place\":\"%s\",\"activity\":\"%s\"}",
      s.tick, s.hunger, s.energy, s.mood, s.social, s.trust, s.apple, s.compost,
      s.fruit, s.gift, s.place, s.activity);
}
