package io.github.arekde.fizjo

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import io.github.arekde.fizjo.ui.FizjoRoot
import io.github.arekde.fizjo.ui.FizjoTheme

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by viewModels { AppViewModel.Factory }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { FizjoTheme { FizjoRoot(vm) } }
    }

    override fun onResume() {
        super.onResume()
        vm.onResume()
    }
}
