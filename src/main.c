#include "npc.h"
#include <curl/curl.h>
const char *endpoint = NULL, *condition = "control";
const char *dialogue = "natural", *model_template = "chatml";
static int select_person(const char *id) {
  for (const Resident *p = people; p->id; p++)
    if (!strcmp(id, p->id)) {
      who = p;
      return 1;
    }
  return 0;
}
static void event(char *id, char *op, char *arg) {
  run("begin immediate");
  char *prior = scalar("select result from events where id=?", id);
  if (prior) {
    puts("duplicate");
    sqlite3_free(prior);
    run("rollback");
    return;
  }
  State s = load();
  char *before = snapshot(s), *reply = NULL, *value = NULL;
  const char *result = "ok";
  if (!strcmp(op, "say")) {
    reply = render(s, arg);
    if (!reply)
      result = "retry";
  } else if (!strcmp(op, "fact")) {
    value = strchr(arg, '=');
    if (!value || value == arg)
      result = "invalid";
    else
      *value++ = 0;
  } else if (!strcmp(condition, "equal")) {
    char *v =
        scalar("select after from frames where c=? and id=?", who->id, id);
    if (v) {
      run("update states set data=? where c=?", v, who->id);
      s = load();
      sqlite3_free(v);
    } else
      result = "missing";
  } else
    result = act(&s, op, arg);
  char *after = snapshot(s);
  run("insert into events(id,c,tick,op,arg,before,after,result) "
      "values(?1,?2,?3->>'tick',?4,?5,?6,?3,?7)",
      id, who->id, after, op, arg, before, result);
  if (value && !strcmp(result, "ok"))
    remember(id, arg, value);
  if (reply) {
    run("insert into turns(c,source,speaker,kind,body) "
        "values(?1,?2,'visitor','assertion',?3),(?1,?2,?4,'report',?5)",
        who->id, id, arg, who->name, reply);
  }
  if (strcmp(before, after))
    run("update states set data=? where c=?", after, who->id);
  run("commit");
  if (reply)
    printf("%s> %s\n", who->name, reply);
  else
    printf("%s %s %s\n", id, result, after);
  sqlite3_free(reply);
  sqlite3_free(before);
  sqlite3_free(after);
}
int main(int argc, char **argv) {
  const char *path = "save.sqlite", *id = "resident_a";
  for (int i = 1; i < argc; i += 2) {
    if (i + 1 >= argc)
      return 2;
    if (!strcmp(argv[i], "--db"))
      path = argv[i + 1];
    else if (!strcmp(argv[i], "--character"))
      id = argv[i + 1];
    else if (!strcmp(argv[i], "--model-endpoint"))
      endpoint = argv[i + 1];
    else if (!strcmp(argv[i], "--dialogue"))
      dialogue = argv[i + 1];
    else if (!strcmp(argv[i], "--template"))
      model_template = argv[i + 1];
    else if (!strcmp(argv[i], "--condition"))
      condition = argv[i + 1];
    else
      return 2;
  }
  if ((strcmp(dialogue, "legacy") && strcmp(dialogue, "natural") && strcmp(dialogue, "compact")) ||
      (strcmp(model_template, "chatml") && strcmp(model_template, "qwen3")))
    return 2;
  if (strcmp(condition, "control") && strcmp(condition, "equal") &&
      strcmp(condition, "persona") && strcmp(condition, "retrieval"))
    return 2;
  if (endpoint && strncmp(endpoint, "http://127.0.0.1:", 17) &&
      strncmp(endpoint, "http://localhost:", 17))
    return 2;
  if (endpoint && (!endpoint[17] || strspn(endpoint + 17, "0123456789") !=
                                        strlen(endpoint + 17)))
    return 2;
  if (sqlite3_open(path, &db) != SQLITE_OK)
    return 2;
  init();
  if (!select_person(id) || curl_global_init(CURL_GLOBAL_DEFAULT))
    return 2;
  setbuf(stdout, NULL);
  puts(endpoint ? "local model" : "model off");
  char line[1024];
  while (fgets(line, sizeof line, stdin)) {
    if (!strchr(line, '\n') && !feof(stdin)) {
      int c;
      while ((c = getchar()) != EOF && c != '\n') {
      }
      puts("too long");
      continue;
    }
    line[strcspn(line, "\r\n")] = 0;
    if (!strcmp(line, "quit"))
      break;
    if (!strncmp(line, "select ", 7)) {
      puts(select_person(line + 7) ? who->name : "invalid");
      continue;
    }
    if (!strcmp(line, "state")) {
      char *v = snapshot(load());
      puts(v);
      sqlite3_free(v);
      continue;
    }
    if (!strcmp(line, "receipts")) {
      Stmt *q =
          query("select json_array(id,c,tick,op,arg,before,after,result,stamp) "
                "from events where c=? order by rowid",
                who->id);
      while (row(q))
        puts(col(q, 0));
      finish(q);
      continue;
    }
    char *op = strchr(line, ' ');
    if (!op || op == line) {
      puts("expected ID operation [argument]");
      continue;
    }
    *op++ = 0;
    char *arg = strchr(op, ' ');
    if (arg)
      *arg++ = 0;
    else
      arg = op + strlen(op);
    event(line, op, arg);
  }
  curl_global_cleanup();
  return sqlite3_close(db) != SQLITE_OK;
}
