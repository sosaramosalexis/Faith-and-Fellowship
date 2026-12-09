(() => {
  const panel=document.getElementById("push-notifications");
  if(!panel)return;
  const button=document.getElementById("push-enable"), status=document.getElementById("push-status");
  const config=window.FF_PUSH_CONFIG||{};
  if(!config.enabled||!config.workerUrl)return;
  panel.hidden=false;
  const say=s=>status.textContent=s;
  const key=s=>Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/")),c=>c.charCodeAt(0));
  button.addEventListener("click",async()=>{
    button.disabled=true;
    try{
      if(!("serviceWorker"in navigator)||!("PushManager"in window))throw Error("This browser does not support push notifications.");
      const cfg=await fetch(config.workerUrl+"/config").then(r=>r.json());
      if(!cfg.enabled||!cfg.publicKey)throw Error("Notifications are not open yet.");
      if(await Notification.requestPermission()!=="granted")throw Error("Permission was not granted.");
      const reg=await navigator.serviceWorker.register("/Faith-and-Fellowship/sw.js");
      const sub=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:key(cfg.publicKey)});
      const res=await fetch(config.workerUrl+"/subscribe",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(sub)});
      if(!res.ok)throw Error("Could not save subscription.");
      say("You're subscribed to browser notifications.");button.textContent="Notifications enabled";
    }catch(e){say(e.message);button.disabled=false;}
  });
})();