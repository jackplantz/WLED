#include "wled.h"
// Stock behaviour for the cube hooks declared in fcn_declare.h. usermods/cube_fx defines the real ones;
// the linker prefers those over these weak defaults.
__attribute__((weak)) bool cubeGate(const IPAddress&, JsonObject) { return true; }
__attribute__((weak)) bool cubeLiveAllowed(const IPAddress&) { return true; }
__attribute__((weak)) bool cubeMemLow() { return false; }
__attribute__((weak)) bool cubeCacheable(const String&) { return false; }
__attribute__((weak)) void cubeWsConn(uint32_t, const IPAddress&, bool) {}
