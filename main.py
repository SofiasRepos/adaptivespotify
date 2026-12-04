import os
import time
import math
import asyncio
import sys
from pynput import keyboard

import spotipy
from spotipy.oauth2 import SpotifyOAuth
from spotipy.exceptions import SpotifyException

# TODO
# Maybe make it compensate in spotify volume if you turn pc volume down?
#
# Make toggle/switch to invert the direction things increase or decrease.
#
# take current volume, consider min & max, consider step thresholds (how many inputs in how much time to increase how far)





# Min & Max should be the lowest you like your music & highest you like during intense things.
# min / rest volume would be grabbed from spotify upon running.
# Before any volume adjustments, there will be a check for if the volume current was not what it was last set to.
# This allows for volume/min adjusting on the fly.
# Detect abrupt changes in volume as manual setting and change that to be baseline, or basically 0 relative to the easing.

# Keys Per Second threshold for registering when focusing.
# Maybe I should make this dynamic.... I could just make it so each second the amount of keys pressed gets tallied.
# Like, 0 would be afk/idle, starting to type, depending on speed could vary from
#kpsRequired = 30


# How long do you want it to take of consistent keystrokes to increase from min to max. (Seconds)
# Rate of change is dependent on this, so adjust based
increaseSteps = 15
decreaseSteps = 60

# Min & Max restricted between 0-100.
minVolume = 40;
maxVolume = 75;

volumeRange = (maxVolume - minVolume)
inverseRange = (minVolume - maxVolume)









def easeInOutQuad(currentStep, minVolume, volumeRange, increaseSteps):
    t = currentStep / (increaseSteps / 2)

    if t < 1:
        return volumeRange / 2 * (t * t) + minVolume
    t -= 1
    return -volumeRange / 2 * ((t * (t - 2)) - 1) + minVolume

def easeInExpo(currentStep, maxVolume, change, totalSteps):
    if currentStep == 0:
        return maxVolume  # start at max volume
    return change * math.pow(2, 10 * (currentStep/totalSteps - 1)) + maxVolume


currentStep = 0
# for step in range(increaseSteps + 1):
#inVol = round(easeInOutQuad(currentStep, minVolume, volumeRange, increaseSteps))

# for step in range(decreaseSteps + 1):
#outVol = round(easeInExpo(currentStep, maxVolume, inverseRange, decreaseSteps))
# repeat every time rece





# print(f"Volume: {volume}")
# Spotifys rate limit is dynamic inside a 30 sec window, if getting error, wait 30 secs (Note for self for when actually put this in a loop)

class spotifyHandler():
    def __init__(self):
        # https://developer.spotify.com/dashboard/applications
        clientID = ""
        clientSecret = ""
        redirectURI = "http://127.0.0.1:6202"

        scope = "user-read-playback-state,user-modify-playback-state" # Permissions
        self.sp = spotipy.Spotify(
            auth_manager=SpotifyOAuth(
                client_id=clientID,
                client_secret=clientSecret,
                redirect_uri=redirectURI,
                scope=scope
                )
            )
        self.rateLimited = False
        self.playback_data = self.updateData()
        self.lastVolume = int(self.playback_data["device"]["volume_percent"])
        pass



    def exception_handling(self, exception):
        if exception.http_status == 403:
            print("API restriction violated, please wait a moment")
            self.rateLimited = True
        else:
            pass

    def updateData(self):
        return self.sp.current_playback()

    def printStatus(self):
        song = self.playback_data["item"]["name"]
        isPlaying = self.playback_data["is_playing"]

        if isPlaying == True:
            print(song)
        else:
            print("Not playing currently.")

    def setVolume(self, volume):
        try:
            self.sp.volume(volume)
            self.rateLimited = False
        except SpotifyException as exception:
            self.exception_handling(exception)

    async def main(self):
        self.playback_data = self.sp.current_playback()

        if self.lastVolume == int(self.playback_data["device"]["volume_percent"]):
            return

        if self.lastVolume != int(self.playback_data["device"]["volume_percent"]):
            print("Manual volume change detected.")
            self.lastVolume = int(self.playback_data["device"]["volume_percent"])
            # set volume here



#print(f"Range {volumeRange}: Volume {vol}")

class keyboardHandler():
    def __init__(self):
        self.inputs = 0
        pass

    def released(self, key):
        self.inputs += 1

    def startListener(self):
        Listener = keyboard.Listener(on_release=self.released)
        Listener.start()

    async def main(self):
        self.handler = spotifyHandler()
        await asyncio.to_thread(self.handler.main)
        while True:
            await asyncio.sleep(1)
            os.system('cls')
            print(
f"""--- Settings ---
Minimum — {minVolume}
Maximum — {maxVolume}
Last KPS Check — {self.inputs}
--------------------
            """)
            self.inputs = 0

async def main():
    handler = keyboardHandler()
    await asyncio.to_thread(handler.startListener)
    await handler.main()

if __name__ == '__main__':
    asyncio.run(main())
