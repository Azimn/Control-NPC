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
