// jasonElectronics — a J-shaped circuit trace with two solder pads.
#include "logo.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <vector>

#include "gfx.h"

namespace {

struct RGB { float r, g, b; };
constexpr RGB kDisc{12, 31, 49}, kInk{61, 235, 192};
constexpr float kStroke = .082f;
const Vec2 trace[] = {{.30f,.55f}, {.30f,.63f}, {.41f,.74f}, {.55f,.74f},
                      {.66f,.63f}, {.66f,.26f}, {.40f,.26f}};
const Vec2 pads[] = {trace[0],trace[6]};
constexpr float padRadius = .09f, holeRadius = .038f;

uint32_t col(RGB c, int a = 255) { return rgba((int)c.r, (int)c.g, (int)c.b, a); }
RGB mix(RGB a, RGB b, float t) { return {a.r + (b.r - a.r) * t, a.g + (b.g - a.g) * t, a.b + (b.b - a.b) * t}; }
float sdSeg(Vec2 p, Vec2 a, Vec2 b, float w) {
    Vec2 ab = b - a;
    float t = std::clamp(dot(p - a, ab) / std::max(1e-9f, dot(ab, ab)), 0.f, 1.f);
    return len(p - (a + ab * t)) - w / 2;
}
float sdInk(Vec2 p) {
    float d = 1.f;
    for (size_t i = 1; i < std::size(trace); ++i)
        d = std::min(d, sdSeg(p, trace[i-1], trace[i], kStroke));
    for (Vec2 v : pads) {
        float r = len(p - v);
        d = std::max(std::min(d, r - padRadius), holeRadius - r);
    }
    return d;
}

}  // namespace

void drawLogo(Gfx& g, Rect r, float opacity) {
    float S = std::min(r.w, r.h);
    Vec2 o(r.x + (r.w - S) / 2, r.y + (r.h - S) / 2);
    auto P = [&](Vec2 p) { return o + p * S; };
    int a = (int)std::lround(255 * opacity);
    uint32_t ink = col(kInk, a);
    float w = std::max(1.5f, S * kStroke);  // stays legible in the menu bar
    g.fillCircle(P({0.5f, 0.5f}), S * 0.5f, col(kDisc, a));
    for (size_t i = 1; i < std::size(trace); ++i)
        g.line(P(trace[i-1]), P(trace[i]), w, ink);
    for (Vec2 v : trace) g.fillCircle(P(v), w/2, ink);
    for (Vec2 v : pads) {
        g.fillCircle(P(v), S * padRadius, ink);
        g.fillCircle(P(v), S * holeRadius, col(kDisc, a));
    }
}

SDL_Surface* makeLogoSurface(int size) {
    SDL_Surface* surf = SDL_CreateSurface(size, size, SDL_PIXELFORMAT_RGBA32);
    if (!surf) return nullptr;
    const float px = 1.f / (float)size;
    auto cover = [&](float sd) { return std::clamp(0.5f - sd / px, 0.f, 1.f); };
    for (int y = 0; y < size; y++) {
        auto* row = (uint8_t*)surf->pixels + (size_t)y * (size_t)surf->pitch;
        for (int x = 0; x < size; x++) {
            Vec2 p(((float)x + 0.5f) * px, ((float)y + 0.5f) * px);
            float aDisc = cover(len(p - Vec2(0.5f, 0.5f)) - 0.5f);
            RGB c = mix(kDisc, kInk, cover(sdInk(p)));
            row[x * 4 + 0] = (uint8_t)std::clamp(c.r, 0.f, 255.f);
            row[x * 4 + 1] = (uint8_t)std::clamp(c.g, 0.f, 255.f);
            row[x * 4 + 2] = (uint8_t)std::clamp(c.b, 0.f, 255.f);
            row[x * 4 + 3] = (uint8_t)(aDisc * 255.f + 0.5f);
        }
    }
    return surf;
}

std::string logoSvg() {
    auto hex = [](RGB c) { char b[8]; snprintf(b, sizeof b, "#%02x%02x%02x", (int)c.r, (int)c.g, (int)c.b); return std::string(b); };
    auto n = [](float v) { char b[16]; snprintf(b, sizeof b, "%.1f", v * 256); return std::string(b); };
    std::string s;
    s += "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 256 256\" width=\"256\" height=\"256\">\n";
    s += "  <title>jasonElectronics</title>\n";
    s += "  <circle cx=\"128\" cy=\"128\" r=\"128\" fill=\"" + hex(kDisc) + "\"/>\n";
    s += "  <polyline fill=\"none\" stroke=\"" + hex(kInk) + "\" stroke-width=\"" + n(kStroke) +
         "\" stroke-linejoin=\"round\" points=\"";
    for (Vec2 v : trace) s += n(v.x) + "," + n(v.y) + " ";
    s += "\"/>\n";
    for (Vec2 v : pads) {
        auto circle = [&](float r, RGB c) {
            return "  <circle cx=\"" + n(v.x) + "\" cy=\"" + n(v.y) + "\" r=\"" + n(r) +
                   "\" fill=\"" + hex(c) + "\"/>\n";
        };
        s += circle(padRadius, kInk) + circle(holeRadius, kDisc);
    }
    return s + "</svg>\n";
}
