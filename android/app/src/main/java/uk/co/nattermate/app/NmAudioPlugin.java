package uk.co.nattermate.app;

import android.content.Context;
import android.media.AudioManager;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** Tells the web app how loud the media volume is, so it can warn when speech would be silent. */
@CapacitorPlugin(name = "NmAudio")
public class NmAudioPlugin extends Plugin {
    @PluginMethod
    public void getVolume(PluginCall call) {
        AudioManager am = (AudioManager) getContext().getSystemService(Context.AUDIO_SERVICE);
        JSObject r = new JSObject();
        if (am == null) {
            r.put("volume", 1.0);
        } else {
            int v = am.getStreamVolume(AudioManager.STREAM_MUSIC);
            int max = am.getStreamMaxVolume(AudioManager.STREAM_MUSIC);
            r.put("volume", max > 0 ? (double) v / max : 1.0);
        }
        call.resolve(r);
    }
}
