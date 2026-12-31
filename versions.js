// version selector: slide the drawing and swap the description
document.querySelectorAll('.vsel').forEach(root=>{const b=root.querySelectorAll('[data-v]'),track=root.querySelector('.vtrack'),panels=root.querySelectorAll('.vpanel');
b.forEach((x,i)=>x.onclick=()=>{track.style.transform=`translateX(-${i*100}%)`;b.forEach((y,j)=>y.setAttribute('aria-pressed',i===j));panels.forEach((p,j)=>p.hidden=i!==j)})});
