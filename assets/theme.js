(function(){function init(c){var k=c.children,bar=document.createElement('div'),d=document.createElement('div'),i;bar.className='cbar';d.className='cdots';
var p=document.createElement('button'),n=document.createElement('button');p.type=n.type='button';p.setAttribute('aria-label','السابق');n.setAttribute('aria-label','التالي');p.textContent='›';n.textContent='‹';
for(i=0;i<k.length;i++)d.appendChild(document.createElement('i'));bar.appendChild(p);bar.appendChild(d);bar.appendChild(n);c.after(bar);
function w(){return k[0].getBoundingClientRect().width+18}function cur(){var m=0,b=1e9,cr=c.getBoundingClientRect();for(i=0;i<k.length;i++){var r=Math.abs(k[i].getBoundingClientRect().left+k[i].offsetWidth/2-(cr.left+c.offsetWidth/2));if(r<b){b=r;m=i}}return m}
function u(){var a=cur();for(i=0;i<d.children.length;i++)d.children[i].className=i==a?'on':''}
function go(s){c.scrollBy({left:s*w(),behavior:'smooth'})}
p.onclick=function(){go(1)};n.onclick=function(){go(-1)};c.addEventListener('scroll',function(){requestAnimationFrame(u)},{passive:true});u()}
var a=document.querySelectorAll('[data-car]');for(var j=0;j<a.length;j++)init(a[j])})();
