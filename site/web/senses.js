// Short synthesized sounds stay on this device and require a user gesture.
export class CampusAudio{
  constructor(){
    this.on=false
    this.step=0
    document.addEventListener('visibilitychange',()=>this.mute())
  }
  async toggle(){
    if(!this.ac){
      const c=this.ac=new AudioContext()
      this.master=c.createGain()
      this.master.gain.value=0
      this.master.connect(c.destination)
      const n=c.createBuffer(1,c.sampleRate*3,c.sampleRate)
      const data=n.getChannelData(0)
      for(let i=0;i<data.length;i++)data[i]=Math.random()*2-1
      this.noise=n
      this.wind=this.stream(520)
      this.rain=this.stream(3900)
      this.motor=this.stream(75,true)
    }
    if(this.ac.state==='suspended')await this.ac.resume()
    this.on=!this.on
    if(!this.on)this.mute()
    return this.on
  }
  stream(freq,osc=false){
    const c=this.ac,gain=c.createGain()
    gain.gain.value=0
    gain.connect(this.master)
    const src=osc?c.createOscillator():c.createBufferSource()
    if(osc){
      src.type='triangle'
      src.frequency.value=freq
      src.connect(gain)
    }else{
      src.buffer=this.noise;src.loop=true
      const filter=c.createBiquadFilter()
      filter.type='bandpass'
      filter.frequency.value=freq
      src.connect(filter).connect(gain)
    }
    src.start()
    return {src,gain:gain.gain}
  }
  mute(){
    if(this.ac)this.master.gain.setTargetAtTime(0,this.ac.currentTime,.032)
  }
  sound(freq,duration,volume,noise=false,delay=0){
    if(!this.on)return
    const c=this.ac,t=c.currentTime+delay,g=c.createGain()
    const src=noise?c.createBufferSource():c.createOscillator()
    if(noise){
      src.buffer=this.noise
      const f=c.createBiquadFilter()
      f.type='lowpass';f.frequency.value=freq
      src.connect(f).connect(g)
    }else{
      src.type='sine';src.frequency.value=freq
      src.connect(g)
    }
    g.connect(this.master)
    g.gain.setValueAtTime(.0001,t)
    g.gain.linearRampToValueAtTime(volume,t+.007)
    g.gain.exponentialRampToValueAtTime(.0001,t+duration)
    src.start(t);src.stop(t+duration+.01)
  }
  tune(){
    for(const [i,n] of [392,523,659,587,784,659,587,523].entries())this.sound(n,.82,.15,false,i*.31)
  }
  update(w){
    if(!this.on||!w.active||document.hidden)return this.mute()
    const t=this.ac.currentTime,ride=w.ride.active
    this.master.gain.setTargetAtTime(.53,t,.08)
    this.wind.gain.setTargetAtTime(w.room?.006:.041+w.velocity*.005,t,.24)
    this.rain.gain.setTargetAtTime(w.engine.climate.kind==='rain'?(w.room?.028:.128):0,t,.32)
    this.motor.gain.setTargetAtTime(ride?Math.min(.072,w.velocity*.013):0,t,.052)
    this.motor.src.frequency.setTargetAtTime(104+22*w.velocity,t,.052)
    if(!ride&&!w.air&&w.velocity>.3&&Math.abs(w.travelled-this.step)>(w.velocity>3?1:.696)){
      this.sound(w.room?515:740,.127,.27,true)
      this.sound(w.room?124:95,.135,.052)
      this.step=w.travelled
    }
  }
}

export function capture(e){
  const r=e.renderer,old=r.getPixelRatio(),c=e.canvas
  const pixelRatio=Math.min(2.5,Math.max(old,2160/Math.max(c.clientWidth,c.clientHeight)))
  try{
    r.setPixelRatio(pixelRatio)
    e.render(true)
    return c.toDataURL('image/png')
  }finally{
    r.setPixelRatio(old)
    e.queue()
  }
}
