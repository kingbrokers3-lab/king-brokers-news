export default {
 async fetch(request, env) {
  const url = new URL(request.url);
  const origin = request.headers.get("Origin") || "";
  const headers = {
   "Access-Control-Allow-Origin": env.ALLOWED_ORIGIN || "*",
   "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
   "Access-Control-Allow-Headers": "Content-Type, X-Telegram-Bot-Api-Secret-Token",
   "Content-Type": "application/json; charset=utf-8"
  };
  if (request.method === "OPTIONS") return new Response(null,{headers});
  const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers});
  if (url.pathname === "/telegram" && request.method === "POST") {
   if (!env.WEBHOOK_SECRET || request.headers.get("X-Telegram-Bot-Api-Secret-Token") !== env.WEBHOOK_SECRET) return json({ok:false},401);
   const update=await request.json();
   const msg=update.channel_post || update.edited_channel_post;
   if (msg) {
    const key=String(msg.chat.id);
    const raw=await env.KB_POSTS.get(key);
    let posts=raw?JSON.parse(raw):[];
    const item={id:msg.message_id,date:new Date((msg.date||0)*1000).toISOString(),text:msg.text||"",caption:msg.caption||"",photo:msg.photo?.length?msg.photo[msg.photo.length-1].file_id:null};
    posts=posts.filter(p=>p.id!==item.id);
    posts.unshift(item);posts=posts.slice(0,100);
    await env.KB_POSTS.put(key,JSON.stringify(posts));
    await env.KB_POSTS.put("latest",JSON.stringify(posts));
   }
   return json({ok:true});
  }
  if (url.pathname === "/api/posts" && request.method === "GET") {
   const raw=await env.KB_POSTS.get("latest");
   return json({posts:raw?JSON.parse(raw):[]});
  }
  if (url.pathname.startsWith("/api/media/") && request.method === "GET") {
   const fileId=decodeURIComponent(url.pathname.slice("/api/media/".length));
   const api=await fetch("https://api.telegram.org/bot"+env.BOT_TOKEN+"/getFile?file_id="+encodeURIComponent(fileId));
   const info=await api.json();
   if(!info.ok)return json({error:"media unavailable"},404);
   const file=await fetch("https://api.telegram.org/file/bot"+env.BOT_TOKEN+"/"+info.result.file_path);
   return new Response(file.body,{headers:{"Access-Control-Allow-Origin":env.ALLOWED_ORIGIN||"*","Content-Type":file.headers.get("Content-Type")||"application/octet-stream","Cache-Control":"public, max-age=3600"}});
  }
  return json({service:"KING BROKERS Telegram bridge",ok:true});
 }
};