const $=id=>document.getElementById(id);
let settings=null,photos=[],filter='all',previewUrl=null,loading=false;
async function api(path,options={}){const r=await fetch(path,{cache:'no-store',...options});const data=await r.json();if(!r.ok)throw new Error(data.error||'요청을 처리하지 못했어요.');return data;}
function fail(error){$('error').hidden=false;$('error').textContent=error.message||'사진첩에 연결하지 못했어요.';}
function render(){
 const visible=filter==='mine'?photos.filter(p=>!p.sample):photos;
 $('gallery').replaceChildren();$('empty').hidden=visible.length>0;
 for(const p of visible){
  const card=document.createElement('article');card.className='photo-card';
  const button=document.createElement('button');button.className='photo-button';button.setAttribute('aria-label',p.title+' 크게 보기');
  const img=document.createElement('img');img.src=p.url;img.alt=p.title;img.loading='lazy';img.width=p.width;img.height=p.height;button.append(img);
  if(p.sample){const tag=document.createElement('span');tag.className='sample-tag';tag.textContent='기본 샘플';button.append(tag);}
  button.addEventListener('click',()=>{$('largePhoto').src=p.url;$('largePhoto').alt=p.title;$('largeTitle').textContent=p.title;$('largeMeta').textContent=p.sample?'사진첩에 함께 담아둔 기본 샘플':new Date(p.created_at).toLocaleDateString('ko-KR')+' · 내가 올린 사진';$('lightbox').showModal();});
  const cap=document.createElement('div');cap.className='photo-caption';const title=document.createElement('h3');title.textContent=p.title;const date=document.createElement('p');date.textContent=p.sample?p.caption:new Date(p.created_at).toLocaleDateString('ko-KR');cap.append(title,date);card.append(button,cap);$('gallery').append(card);
 }
 $('photoCount').textContent=visible.length+'장';$('mineCount').textContent=photos.filter(p=>!p.sample).length;
 document.querySelectorAll('.filter').forEach(b=>{b.classList.toggle('active',b.dataset.filter===filter);b.setAttribute('aria-pressed',String(b.dataset.filter===filter));});
 document.querySelectorAll('.upload-trigger').forEach(b=>{b.disabled=!settings?.upload_enabled;});
}
async function load(){if(loading)return;loading=true;$('refresh').disabled=true;
 try{const [info,result]=await Promise.all([api('/api/info'),api('/api/photos')]);settings=info;photos=result.photos;
  $('albumTitle').textContent=info.album_title;document.title=info.album_title+' · MOMENT';$('albumDescription').textContent=info.album_description;
  document.documentElement.style.setProperty('--accent',info.accent_color);document.body.classList.toggle('layout-v2',info.layout==='editorial');
  $('layoutTag').textContent=info.layout==='editorial'?'새로운 보기 · EDITORIAL':'좋아하는 순간, 차곡차곡';
  $('version').textContent=info.version+(info.preview?' · 로컬 미리보기':'');$('environment').textContent=info.environment;$('instance').textContent=info.instance;$('podUid').textContent=info.pod_uid||'로컬 실행에서는 제공하지 않음';$('passwordState').textContent=info.upload_password_required?'설정됨':'사용하지 않음';$('storageMode').textContent=info.storage_mode;
  $('uploadHint').hidden=info.upload_enabled;$('passwordField').hidden=!info.upload_password_required;$('uploadPassword').required=info.upload_password_required;
  $('error').hidden=true;render();
 }catch(error){fail(error);}finally{loading=false;$('refresh').disabled=false;}
}
function setPreview(){if(previewUrl)URL.revokeObjectURL(previewUrl);const file=$('photoFile').files[0];$('uploadPreview').hidden=!file;$('fileLabel').textContent=file?file.name:'사진을 선택하거나 여기에 놓아주세요';if(file){previewUrl=URL.createObjectURL(file);$('uploadPreview').src=previewUrl;}}
document.querySelectorAll('.upload-trigger').forEach(b=>b.addEventListener('click',()=>{if(!settings?.upload_enabled)return;$('uploadError').hidden=true;$('uploadDialog').showModal();}));
$('closeUpload').addEventListener('click',()=>$('uploadDialog').close());$('closeLightbox').addEventListener('click',()=>$('lightbox').close());
for(const id of ['uploadDialog','lightbox'])$(id).addEventListener('click',e=>{if(e.target===$(id)){const r=$(id).getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$(id).close();}});
$('photoFile').addEventListener('change',setPreview);
$('dropzone').addEventListener('dragover',e=>{e.preventDefault();$('dropzone').classList.add('dragover');});$('dropzone').addEventListener('dragleave',()=>$('dropzone').classList.remove('dragover'));
$('dropzone').addEventListener('drop',e=>{e.preventDefault();$('dropzone').classList.remove('dragover');if(e.dataTransfer.files.length){const transfer=new DataTransfer();transfer.items.add(e.dataTransfer.files[0]);$('photoFile').files=transfer.files;setPreview();}});
$('uploadForm').addEventListener('submit',async e=>{e.preventDefault();const file=$('photoFile').files[0];if(!file)return;if(file.size>8*1024*1024){$('uploadError').hidden=false;$('uploadError').textContent='사진은 8MB 이하로 올려주세요.';return;}
 $('submitUpload').disabled=true;$('submitUpload').textContent='사진 담는 중…';$('uploadError').hidden=true;
 try{const result=await api('/api/photos',{method:'POST',body:new FormData($('uploadForm'))});filter='mine';await load();$('uploadDialog').close();$('uploadForm').reset();setPreview();$('status').textContent='“'+result.photo.title+'” 사진을 담았어요.';}
 catch(error){$('uploadError').hidden=false;$('uploadError').textContent=error.message;}
 finally{$('submitUpload').disabled=false;$('submitUpload').textContent='사진 올리기';}
});
document.querySelectorAll('.filter').forEach(b=>b.addEventListener('click',()=>{filter=b.dataset.filter;$('status').textContent='';render();}));
$('refresh').addEventListener('click',()=>{$('status').textContent='';load();});$('detailsToggle').addEventListener('click',()=>{$('details').hidden=!$('details').hidden;$('detailsToggle').setAttribute('aria-expanded',String(!$('details').hidden));});
load();
