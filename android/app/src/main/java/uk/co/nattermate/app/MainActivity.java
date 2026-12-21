package uk.co.nattermate.app;

import android.os.Bundle;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(NmAudioPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
