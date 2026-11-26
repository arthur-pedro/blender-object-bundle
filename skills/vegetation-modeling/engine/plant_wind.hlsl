// plant_wind.hlsl: reference shader code for plants made with vegetation-modeling (MIT, see LICENSE).
//
// Plain HLSL with no engine includes: paste the functions into your own shader (Unity URP/HDRP/Built-in, Godot via a
// port to its shading language, Unreal custom node...). Three effects:
//   1. PlantInWind   - vertex: each leaf flaps around its own baked center, grass trembles, the whole plant sways;
//   2. SeeThroughClip - fragment: the plant dissolves in a stippled pattern where it hides the player;
//   3. StippledShadow - fragment: soft shadow edge as a stipple (5 Vogel-disk taps rotated by screen noise).
//
// Leaf centers come from plants.bake_leaf_pivots(): UV map "Pivot" = (x, y) and "PivotZ" = (z, 1), in Blender
// coordinates. A Y-up engine (Unity with "bake axis conversion" on the FBX import, Godot) usually receives Blender
// (x, y, z) as object (x, z, y): pivotOS = float3(uv.x, uv2.x, uv.y). Check once by reading the imported mesh.
// Vertices that are not leaves carry uv2 = (0, 0).

// ---- noise --------------------------------------------------------------------------------------------------------------
float Hash21(float2 p)
{
    p = frac(p * float2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return frac(p.x * p.y);
}

float ValueNoise(float2 p)                       // 0..1
{
    float2 i = floor(p);
    float2 f = frac(p);
    float a = Hash21(i), b = Hash21(i + float2(1, 0)), c = Hash21(i + float2(0, 1)), d = Hash21(i + float2(1, 1));
    float2 u = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
}

// One wind field for everything (grass, bushes, trees): two octaves of gusts that travel along the wind direction.
// windDir = normalized xz direction, strength in meters, time in seconds. Returns an xz offset.
float2 WindOffset(float2 xz, float2 windDir, float strength, float time)
{
    float n = saturate((ValueNoise(xz * 0.6 + windDir * time * 6.0) - 0.1) / 0.8)
            + saturate((ValueNoise(xz * 0.3 + windDir * time * 1.2) - 0.1) / 0.8);
    return windDir * strength * (n - 1.0);
}

// Interleaved gradient noise (Jimenez 2014): a cheap, stable per-pixel threshold for stipple patterns.
float ScreenNoise(float2 pixel)
{
    return frac(52.9829189 * frac(dot(pixel, float2(0.06711056, 0.00583715))));
}

// ---- 1. plant in the wind (vertex) --------------------------------------------------------------------------------------
float3 RotateAround(float3 v, float3 k, float a)  // Rodrigues: v around unit axis k by a radians
{
    float c = cos(a), s = sin(a);
    return v * c + cross(k, v) * s + k * dot(k, v) * (1.0 - c);
}

struct PlantWind
{
    float2 dir;        // wind direction (xz, normalized)
    float strength;    // gust size (m)
    float time;        // wind clock (s); the leaf flutter uses `clock` so it never stops
    float clock;       // real time (s)
    float sway;        // how far the whole plant follows the gusts at full height (m), e.g. 0.3 leaves, 0.35 grass
    float flutter;     // leaf: oscillation (rad), e.g. 0.45; no pivot: trembling along the normal (m), e.g. 0.015
    float tilt;        // leaf: extra tilt per meter of gust (rad), e.g. 3; 0 = grass mode (tremble along the normal)
    float height;      // object height where the sway is full and the canopy middle (m), e.g. 3 for trees
};

// posWS/normalWS: world position and normal (modified in place). posOS: object position. pivotOS: leaf center in object
// space (from the baked UVs); isLeaf: uv2.y > 0.5. objectToWorld: the object matrix.
void PlantInWind(inout float3 posWS, inout float3 normalWS, float3 posOS, float3 pivotOS, bool isLeaf,
                 float4x4 objectToWorld, PlantWind w)
{
    float3 pOS = isLeaf ? pivotOS : posOS;
    float3 pivotWS = mul(objectToWorld, float4(pOS, 1.0)).xyz;
    float h = saturate(pOS.y / max(w.height, 0.01));           // the foot stays put
    float2 gust = WindOffset(pivotWS.xz, w.dir, w.strength, w.time);
    float force = length(gust);
    float phase = dot(pivotWS, float3(3.1, 2.3, 1.7));          // every leaf at its own rhythm
    if (isLeaf)
    {
        // flap around a LYING axis tangent to the canopy (up and down), never around the normal (that spins like a
        // propeller); the normal turns along so the light flickers too
        float3 radial = pOS - float3(0, w.height, 0);
        float3 axisOS = cross(radial, float3(0, 1, 0));
        axisOS = dot(axisOS, axisOS) > 1e-4 ? normalize(axisOS) : float3(1, 0, 0);
        float3 axis = normalize(mul((float3x3)objectToWorld, axisOS));
        float rate = 2.6 + frac(phase * 0.37) * 1.8;
        float angle = force * w.tilt + sin(w.clock * rate + phase) * w.flutter * (0.4 + force);
        posWS = pivotWS + RotateAround(posWS - pivotWS, axis, angle);
        normalWS = RotateAround(normalWS, axis, angle);
    }
    else if (w.tilt <= 0.0)
    {
        // grass and flowers: tremble along the normal. NOT for fruits or trunks painted with a leaf material: with
        // tilt > 0 they only follow the sway (a fruit that trembles along its normal "inflates and deflates")
        posWS += normalWS * (sin(w.clock * 4.0 + phase) * (0.35 + force) * w.flutter * h);
    }
    posWS += float3(gust.x, 0, gust.y) * (w.sway * h);           // the same sway for trunk and canopy: never detaches
}

// ---- 2. see-through near the player (fragment) --------------------------------------------------------------------------
// playerScreen = player's position in screen uv (0..1); playerDistance = camera-to-player distance (0 = off).
// Pixels closer to the camera than the player and near the player on screen are clipped in a stipple that grows denser
// toward the player. Apply to the whole tree (trunk, branches, leaves, fruits), or the trunk stays visible.
float SeeThroughClip(float2 screenUV, float2 screenSize, float3 cameraPos, float3 posWS, float2 playerScreen,
                     float playerDistance, float inner, float outer)    // e.g. inner 0.11, outer 0.57
{
    if (playerDistance <= 0.0 || distance(cameraPos, posWS) >= playerDistance - 1.0)
        return 1.0;
    float2 d = (screenUV - playerScreen) * float2(screenSize.x / screenSize.y, 1.0);
    return smoothstep(inner, outer, length(d)) - ScreenNoise(screenUV * screenSize);    // clip(value)
}

// ---- 3. stippled shadow (fragment) ----------------------------------------------------------------------------------------
// Replace the shadow-map filter with 5 taps on a Vogel disk rotated per pixel by the screen noise: the penumbra becomes
// a fine stipple instead of a blur (the toy look). texel = 1 / shadow map size; spread = radius in texels (e.g. 3).
// SampleShadow(uv, depth) = your engine's hardware comparison sample (0 = shadowed, 1 = lit).
#define VOGEL_SHADOW(result, shadowCoord, pixel, texel, spread, SampleShadow)                                  \
{                                                                                                             \
    float phi_ = ScreenNoise(pixel) * 6.28318530718;                                                          \
    float sum_ = 0.0;                                                                                         \
    [unroll] for (int k_ = 0; k_ < 5; k_++)                                                                   \
    {                                                                                                         \
        float th_ = k_ * 2.399963229728653 + phi_;                                                            \
        float2 o_ = float2(cos(th_), sin(th_)) * sqrt((k_ + 0.5) / 5.0) * (texel) * (spread);                 \
        sum_ += SampleShadow((shadowCoord).xy + o_, (shadowCoord).z);                                         \
    }                                                                                                         \
    result = sum_ / 5.0;                                                                                      \
}

// Unity URP example (inside a lit fragment, with the main light shadow keywords):
//   float4 sc = TransformWorldToShadowCoord(posWS);
//   float4 cs = TransformWorldToHClip(posWS);
//   float2 pixel = (cs.xy / cs.w * 0.5 + 0.5) * _ScreenParams.xy;
//   #define URP_SHADOW(uv, z) SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(uv, z))
//   float att; VOGEL_SHADOW(att, sc, pixel, _MainLightShadowmapSize.xy, 3.0, URP_SHADOW)
//   att = BEYOND_SHADOW_FAR(sc) ? 1.0 : LerpWhiteTo(att, GetMainLightShadowParams().x);
// Run PlantInWind in the shadow-caster and depth passes too, so the shadow moves with the leaves.
