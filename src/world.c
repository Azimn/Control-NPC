#include "npc.h"
static int clamp(int x, int lo) { return x < lo ? lo : x > 100 ? 100 : x; }
#define IS(a, b) (strcmp(a, b) == 0)
static void move(State *s, const char *dest) {
  strcpy(s->place, dest);
  strcpy(s->activity, "move");
}
static void routine(State *s) {
  int hour = (s->tick + 8) % 24;
  int score[] = {s->fruit ? s->hunger : 0,
                 100 - s->energy + (hour < 6 || hour >= 22 ? 45 : 0), s->social,
                 hour >= 9 && hour < 17 ? 55 : 0, 30};
  const char *dest[] = {"kitchen", "room", "room",
                        IS(who->name, "Iris") ? "garden" : "room", s->place};
  const char *actions[] = {"eat", "rest", "socialize", "work", "idle"};
  int best = 0;
  for (int i = 1; i < 5; i++)
    if (score[i] > score[best])
      best = i;
  if (!IS(dest[best], s->place)) {
    move(s, dest[best]);
    return;
  }
  strcpy(s->activity, actions[best]);
  switch (best) {
  case 0:
    s->fruit--;
    s->hunger = clamp(s->hunger - 60, 0);
    break;
  case 1:
    s->energy = clamp(s->energy + 40, 0);
    break;
  case 2:
    s->social = 0;
    s->mood = clamp(s->mood + 10, 0);
    break;
  case 3:
    s->energy = clamp(s->energy - 6, 0);
    if (IS(s->place, "garden"))
      s->fruit = clamp(s->fruit + 1, 0);
    break;
  }
}
/* Trusted paired field measurements, not visitor assertions or model output. */
static int yields(const char *arg, long *compost, long *plain) {
  char *end;
  if (!isdigit((unsigned char)*arg))
    return 0;
  *compost = strtol(arg, &end, 10);
  if (*end != ' ' || !isdigit((unsigned char)end[1]))
    return 0;
  *plain = strtol(end + 1, &end, 10);
  return !*end && *compost >= 0 && *compost <= 100 &&
         *plain >= 0 && *plain <= 100;
}
const char *act(State *s, const char *op, const char *arg) {
  if (IS(op, "tick")) {
    s->tick++;
    s->hunger = clamp(s->hunger + 9, 0);
    s->energy = clamp(s->energy - 5, 0);
    s->social = clamp(s->social + 7, 0);
    s->mood = clamp(s->mood + (s->hunger > 75 ? -5 : 1), 0);
    routine(s);
  } else if (IS(op, "invite")) {
    if (!IS(arg, "garden") && !IS(arg, "room") && !IS(arg, "kitchen"))
      return "unreachable";
    if (s->energy < 15)
      return "too tired";
    move(s, arg);
  } else if (IS(op, "offer")) {
    if (!IS(arg, "apple") || !s->gift)
      return "unavailable";
    s->gift--;
    s->fruit = clamp(s->fruit + 1, 0);
    s->trust = clamp(s->trust + 5, -100);
    s->apple = clamp(s->apple + 4, -100);
  } else if (IS(op, "trial")) {
    long compost, plain;
    if (!yields(arg, &compost, &plain))
      return "invalid";
    if (!IS(s->place, "garden"))
      return "unreachable";
    if (s->energy < 6)
      return "too tired";
    s->energy -= 6;
    strcpy(s->activity, "trial");
    s->compost = clamp(s->compost + (compost > plain ? 20 :
                                   compost < plain ? -20 : 0), -100);
  } else if (IS(op, "cultivate")) {
    /* The operator offers the opportunity; the character chooses treatment. */
    if (*arg)
      return "invalid";
    if (!IS(s->place, "garden"))
      return "unreachable";
    if (s->energy < 6)
      return "too tired";
    if (s->fruit >= 100)
      return "unavailable";
    s->energy -= 6;
    s->fruit++;
    strcpy(s->activity, s->compost > 0 ? "compost" : "plain");
  } else if (IS(op, "verify")) {
    if (IS(arg, "compost increased yield"))
      s->compost = clamp(s->compost + 70, -100);
    else if (IS(arg, "compost reduced yield"))
      s->compost = clamp(s->compost - 70, -100);
    else
      return "unknown evidence";
  } else
    return "invalid";
  return "ok";
}
