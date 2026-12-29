-- from a savestate: the ppu registers at given scanlines of one frame. LOAD, AT (frame), LINES "100,160,..."
local f=io.open(os.getenv("OUT").."/lines.txt","w"); local n,at=0,tonumber(os.getenv("AT")); local want,done={},{}
for l in string.gmatch(os.getenv("LINES"),"%d+") do want[tonumber(l)]=true end
local rd=false
emu.addMemoryCallback(function()
  if not rd then rd=true; local h=io.open(os.getenv("LOAD"),"rb"); local s=h:read("a"); h:close(); emu.loadSavestate(s); return end
  if n~=at then return end
  local s=emu.getState(); local l=s["ppu.scanline"]
  if want[l] and not done[l] then done[l]=true; local t={string.format("line %d main %02X sub %02X mode %d bright %d",l,s["ppu.mainScreenLayers"],s["ppu.subScreenLayers"],s["ppu.bgMode"],s["ppu.screenBrightness"])}
    for i=0,2 do t[#t+1]=string.format("BG%d map %04X chr %04X h %d v %d",i+1,s["ppu.layers["..i.."].tilemapAddress"],s["ppu.layers["..i.."].chrAddress"],s["ppu.layers["..i.."].hscroll"],s["ppu.layers["..i.."].vscroll"]) end
    t[#t+1]=string.format("math %d obj %04X fixed %04X",s["ppu.colorMathEnabled"],s["ppu.oamBaseAddress"],s["ppu.fixedColor"]); f:write(table.concat(t," | ").."\n") end
end,emu.callbackType.exec,0,0xFFFFFF)
emu.addEventCallback(function() n=n+1; if n>at then
  for c=0,7 do local b=0x4300+c*16; local M=emu.memType.snesMemory; f:write(string.format("hdma %d ctl %02X -> 21%02X table %02X%02X%02X\n",c,emu.read(b,M),emu.read(b+1,M),emu.read(b+4,M),emu.read(b+3,M),emu.read(b+2,M))) end
  f:close(); emu.stop(0) end end,emu.eventType.endFrame)
