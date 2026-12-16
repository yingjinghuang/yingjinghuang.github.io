// Preserve the existing public Cloudflare Web Analytics configuration on the live host only.
if(location.hostname==='yingjinghuang.github.io' && location.protocol==='https:'){
  const beacon=document.createElement('script');
  beacon.type='module';
  beacon.src='https://static.cloudflareinsights.com/beacon.min.js';
  beacon.dataset.cfBeacon='{"token":"3951dcb7629b43fb8d6fcf7bc568fe43"}';
  document.head.appendChild(beacon);
}
