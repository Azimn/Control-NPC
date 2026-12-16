#include "npc.h"
#include <curl/curl.h>
#ifdef _WIN32
#include <windows.h>
double now(void) {
  LARGE_INTEGER t, f;
  QueryPerformanceFrequency(&f);
  QueryPerformanceCounter(&t);
  return 1000.0 * t.QuadPart / f.QuadPart;
}
#else
#include <sys/time.h>
double now(void) {
  struct timeval t;
  gettimeofday(&t, NULL);
  return t.tv_sec * 1000.0 + t.tv_usec / 1000.0;
}
#endif
typedef struct {
  char bytes[65536];
  size_t n;
  double first;
} Buffer;
static size_t capture(char *data, size_t size, size_t count, void *ctx) {
  Buffer *b = ctx;
  size_t len = size * count;
  if (len >= sizeof b->bytes - b->n || memchr(data, 0, len))
    return 0;
  if (!b->n)
    b->first = now();
  memcpy(b->bytes + b->n, data, len);
  b->n += len;
  b->bytes[b->n] = 0;
  return len;
}
static int post(const char *path, char *body, Buffer *b) {
  CURL *c = curl_easy_init();
  if (!c)
    return 0;
  char *url = sqlite3_mprintf("%s/%s", endpoint, path);
  struct curl_slist *headers =
      curl_slist_append(NULL, "Content-Type: application/json");
  curl_easy_setopt(c, CURLOPT_HTTPHEADER, headers);
  curl_easy_setopt(c, CURLOPT_URL, url);
  curl_easy_setopt(c, CURLOPT_NOPROXY, "*");
  curl_easy_setopt(c, CURLOPT_TIMEOUT, 90L);
  curl_easy_setopt(c, CURLOPT_FAILONERROR, 1L);
  curl_easy_setopt(c, CURLOPT_POSTFIELDS, body);
  curl_easy_setopt(c, CURLOPT_WRITEFUNCTION, capture);
  curl_easy_setopt(c, CURLOPT_WRITEDATA, b);
  CURLcode rc = curl_easy_perform(c);
  curl_easy_cleanup(c);
  curl_slist_free_all(headers);
  sqlite3_free(url);
  return rc == CURLE_OK;
}
static int valid(char *json) {
  Stmt *q = query("select json_valid(?)", json);
  int ok = row(q) && sqlite3_column_int(q, 0);
  finish(q);
  return ok;
}
static char *decode(Buffer *b, double start, double cost, int tokens) {
  char speech[769] = "";
  int done = 0;
  for (char *line = strtok(b->bytes, "\r\n"); line;
       line = strtok(NULL, "\r\n")) {
    if (done || strncmp(line, "data: ", 6) || !valid(line + 6))
      return NULL;
    Stmt *q = query(
        "select "
        "?1->>'content',?1->>'stop',json_extract(?1,'$.timings.predicted_per_"
        "second'),?1-"
        ">>'tokens_predicted' where json_type(?1,'$.content')='text' and "
        "json_type(?1,'$.stop') in ('true','false') and instr(?1,'\\u0000')=0",
        line + 6);
    if (!row(q) || strlen(speech) + strlen(col(q, 0)) >= sizeof speech) {
      finish(q);
      return NULL;
    }
    strcat(speech, col(q, 0));
    done = sqlite3_column_int(q, 1);
    if (done)
      fprintf(stderr,
              "metric prompt=%d retrieval_ms=%.3f ttft_ms=%.2f tps=%.2f "
              "generated=%d\n",
              tokens, cost, b->first - start, sqlite3_column_double(q, 2),
              sqlite3_column_int(q, 3));
    finish(q);
  }
  int visible = 0;
  for (unsigned char *p = (unsigned char *)speech; *p; p++) {
    if (iscntrl(*p))
      return NULL;
    if (!isspace(*p))
      visible = 1;
  }
  return done && visible ? sqlite3_mprintf("%s", speech) : NULL;
}
char *render(State s, const char *message) {
  if (!endpoint || !*message)
    return NULL;
  double cost = 0;
  for (int depth = 3; depth >= 0; depth--) {
    double t = now();
    char *prompt = context(s, message, depth);
    cost += now() - t;
    Buffer b = {{0}, 0, 0};
    char *body = scalar("select "
                        "json_object('content',?,'parse_special',json('true'),'"
                        "add_special',json('true'))",
                        prompt);
    int ok = post("tokenize", body, &b);
    sqlite3_free(body);
    if (!ok || !valid(b.bytes)) {
      sqlite3_free(prompt);
      return NULL;
    }
    char *n = scalar("select json_array_length(?1,'$.tokens') where "
                     "json_type(?1,'$.tokens')='array'",
                     b.bytes);
    int tokens = n ? atoi(n) : 0;
    sqlite3_free(n);
    if (tokens < 1 || tokens > 1952) {
      sqlite3_free(prompt);
      continue;
    }
    body = scalar("select "
                  "json_object('prompt',?,'stream',json('true'),'temperature',"
                  "0.45,'repeat_penalty',1.12,'seed',73,'n_predict',96,'cache_"
                  "prompt',json('false'),'"
                  "stop',json_array(char(10),'<|im_end|>'))",
                  prompt);
    sqlite3_free(prompt);
    b.n = 0;
    t = now();
    ok = post("completion", body, &b);
    sqlite3_free(body);
    return ok ? decode(&b, t, cost, tokens) : NULL;
  }
  return NULL;
}
