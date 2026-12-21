#version 330 core
// GLSL 330 reference. Capture cadence is controlled by CPU, not display time.
uniform sampler2D u_cameraFrame;
uniform float u_borderFraction;
uniform float u_exposure;
uniform float u_contrast;
uniform float u_gamma;
uniform float u_noiseAmount;
uniform float u_scanlineAmount;
uniform float u_time;
uniform vec3 u_tint;
in vec2 v_uv;
out vec4 fragColor;
float hash21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){
 vec2 lo=vec2(u_borderFraction), hi=vec2(1.0-u_borderFraction);
 if(any(lessThan(v_uv,lo))||any(greaterThan(v_uv,hi))){fragColor=vec4(0,0,0,1);return;}
 vec2 uv=(v_uv-lo)/(hi-lo);
 ivec2 sz=textureSize(u_cameraFrame,0);
 ivec2 px=clamp(ivec2(floor(uv*vec2(sz))),ivec2(0),sz-1);
 vec2 center=(vec2(px)+.5)/vec2(sz);
 float y=texture(u_cameraFrame,center).r*u_exposure;
 y=clamp((y-.5)*u_contrast+.5,0,1);
 y=pow(max(y,0),max(u_gamma,.001));
 float n=(hash21(floor(gl_FragCoord.xy)+floor(u_time*15.0))-.5)*u_noiseAmount;
 float scan=1.0-u_scanlineAmount*mod(floor(gl_FragCoord.y),2.0);
 fragColor=vec4(clamp((y+n)*scan,0,1)*u_tint,1);
}
