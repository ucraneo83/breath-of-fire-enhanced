-- from a savestate: which code writes / reads work ram ranges. LOAD, END, OUT, W="name:lo-hi,...", RD="name:lo-hi,..." (hex offsets in $7E)
local f=io.open(os.getenv("OUT").."/"..(os.getenv("TAG") or "range")..".txt","w"); local n,last,seen,ord=0,tonumber(os.getenv("END")),{},{}
local W=emu.memType.snesWorkRam
local function add(kind,list) for t,a,b in string.gmatch(list or "","(%w+):(%x+)-(%x+)") do
  emu.addMemoryCallback(function(ad,v) if n<1 then return end local s=emu.getState(); local k=string.format("%s %s %02X:%04X",kind,t,s["cpu.k"],s["cpu.pc"]); local e=seen[k]
    if not e then local sp=s["cpu.sp"]; local b={}; for i=1,6 do b[i]=string.format("%02X",emu.read(sp+i,W)) end; e={c=0,lo=ad,hi=ad,f=n,st=table.concat(b," "),d=s["cpu.d"],v=v}; seen[k]=e; ord[#ord+1]=k end
    e.c=e.c+1; e.l=n; if ad<e.lo then e.lo=ad end; if ad>e.hi then e.hi=ad end end, kind=="W" and emu.callbackType.write or emu.callbackType.read,tonumber(a,16),tonumber(b,16),emu.cpuType.snes,W) end end
add("W",os.getenv("W")); add("R",os.getenv("RD"))
local ready=false
emu.addMemoryCallback(function() if not ready then ready=true; local h=io.open(os.getenv("LOAD"),"rb"); local s=h:read("a"); h:close(); emu.loadSavestate(s) end end,emu.callbackType.exec,0,0xFFFFFF)
emu.addEventCallback(function() n=n+1; if n>=last then for _,k in ipairs(ord) do local e=seen[k]; f:write(string.format("%s x%d f%d-%d %04X-%04X first %02X d=%04X stack %s\n",k,e.c,e.f,e.l,e.lo,e.hi,e.v,e.d,e.st)) end f:close(); emu.stop(0) end end,emu.eventType.endFrame)
