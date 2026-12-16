#include <ctype.h>
#include <sqlite3.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef struct {
  const char *id, *name, *voice, *secret;
  int preference;
} Resident;
typedef struct {
  int tick, hunger, energy, mood, social, trust, apple, compost, fruit, gift;
  char place[16], activity[16];
} State;
extern const Resident people[];
extern const Resident *who;
extern const char *endpoint, *condition;
extern const char *dialogue, *model_template;
extern sqlite3 *db;
typedef sqlite3_stmt Stmt;
Stmt *query(const char *sql, ...);
int row(Stmt *s);
void finish(Stmt *s);
#define col(s, n) ((const char *)sqlite3_column_text(s, n))
char *scalar(const char *sql, ...);
void run(const char *sql, ...);
void init(void);
State load(void);
char *snapshot(State s);
const char *act(State *s, const char *op, const char *arg);
void remember(const char *id, const char *key, const char *value);
char *context(State s, const char *message, int depth);
char *render(State s, const char *message);
double now(void);
