"""Procedural room tone. Run in an empty output directory with Python 3."""
import array
import random
import wave
import sys
from math import sin, exp, tau

rng = random.Random(147)
rate = 48000
seconds = 5
samples = array.array('h')
left, right = [], []
air = [0., 0.]
street = [0., 0.]
tyre = [0., 0.]
bass = [0., 0.]
motor = [0., 0.]
noise = [0., 0.]
drops = [.32, 1.27, 2.24, 3.18, 4.13]
for frame in range(rate * seconds):
    t = frame / rate
    angle = tau * (1.04*t + .014*t*t)
    thump = sum(exp(-22*(t-x)) * sin(tau*(83-37*(t-x))*(t-x))
                for x in drops if 0 < t-x < .32)
    cycle = sin(tau*98.67*t + .9*sin(angle)) + .27*sin(tau*197.34*t + .8*sin(angle))
    vibration = .057*cycle*(.82+.17*sin(angle)) + .028*sin(tau*50*t)
    # A car crosses the windows. The closest pass lines up with the gold reflection.
    dt = t-2.62
    pass_by = exp(-2.45*dt**2)
    pan = dt/(.12+dt*dt)**.5
    motor_phase = tau*(86.5*t-8.7*(.09+dt*dt)**.5)
    for ch, channel in enumerate((left, right)):
        white = rng.uniform(-1, 1)
        air[ch] += .137*(white-air[ch])
        motor[ch] += .025*(air[ch]-motor[ch])
        noise[ch] += .004*(motor[ch]-noise[ch])
        vent = (air[ch]-motor[ch])*.056
        rumble = (motor[ch]-noise[ch])*(.41+.12*sin(angle+ch*.53))
        drum = (.69+.31*ch)*(vibration + .094*thump)
        distant = .018*sin(tau*151.32*t+ch*.3) * (.62+.33*sin(tau*.41*t))
        street[ch] += .23*(white-street[ch])
        tyre[ch] += .051*(street[ch]-tyre[ch])
        bass[ch] += .009*(tyre[ch]-bass[ch])
        rain = .024*(street[ch]-tyre[ch])
        road = .32*(tyre[ch]-bass[ch]) + .042*sin(motor_phase+ch*.25)
        pass_sound = road * pass_by * (1 + (2*ch-1)*.45*pan)
        channel.append(.88*vent + rumble + .81*drum + .56*distant + rain + pass_sound)
for n in range(len(left)):
    t = n/rate
    fade = min(1., t/.11, (seconds-t)/.24)
    for a,b in ((left,right),(right,left)):
        mix = a[n]
        for delay, gain in ((803,.16),(1792,.12),(3218,.06),(5365,.04)):
            if n>=delay:
                mix += gain*b[n-delay]
        samples.append(round(max(-1,min(1,mix*fade))*32766))
if sys.byteorder != 'little':
    samples.byteswap()
with wave.open('room.wav','wb') as audio:
    audio.setparams((2,2,rate,0,'NONE','not compressed'))
    audio.writeframes(samples.tobytes())
