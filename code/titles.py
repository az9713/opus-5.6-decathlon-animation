"""prints the ffmpeg drawtext chain: scene titles (small, bottom left, 2.6 s each)"""
import subprocess
F=subprocess.run(['fc-match','-f','%{file}','serif:bold'],capture_output=True,text=True).stdout
T=[(.6,'FOUR YEARS AGO',3.2,'decathlon final, last event'),(10.3,'TONIGHT',2.6,'event 1 - 100 metres'),(23.3,'LONG JUMP',2.3,'event 2'),(35.3,'SHOT PUT',2.3,'event 3'),(46.3,'HIGH JUMP',2.3,'event 4'),(59.3,'400 METRES',2.3,'event 5'),(71.3,'110 METRES HURDLES',2.3,'event 6'),(83.3,'DISCUS',2.3,'event 7'),(96.3,'POLE VAULT',2.3,'event 8'),(112.3,'JAVELIN',2.3,'event 9'),(123.3,'1500 METRES',2.6,'event 10 - the last chance')]
o=[]
for t,a,n,b in T:
    al=f"if(lt(t,{t}),0,if(lt(t,{t+.35:.2f}),(t-{t})/.35,if(lt(t,{t+n:.2f}),1,max(0,1-(t-{t+n:.2f})/.4))))"
    for s,z,y in ((a,34,86),(b,19,44)): o.append(f"drawtext=fontfile={F}:text='{s}':fontsize={z}:fontcolor=white@0.92:shadowcolor=black@0.6:shadowx=2:shadowy=2:x=56:y=h-{y}:alpha='{al}':enable='between(t,{t},{t+n+.5:.2f})'")
for n,(z,y,x) in enumerate(((15,48,'Motion reference - AthleticsPose by Suzuki Tanaka Yeung and Fujii 2025 - CC BY-NC-SA 4.0 - adapted'),(15,26,'Human model - MakeHuman CC0'))):      # credits under the end title
    o.append(f"drawtext=fontfile={F}:text='{x}':fontsize={z}:fontcolor=white@0.8:shadowcolor=black@0.6:shadowx=1:shadowy=1:x=56:y=h-{y}:alpha='if(lt(t,148.8),0,min(1,(t-148.8)/.6))':enable='gte(t,148.7)'")
print(','.join(o))
