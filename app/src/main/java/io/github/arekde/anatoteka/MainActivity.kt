package io.github.arekde.anatoteka

import android.content.Context
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.lifecycle.ViewModelProvider
import io.github.arekde.anatoteka.ui.AnatotekaRoot
import io.github.arekde.anatoteka.ui.AnatotekaTheme

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by lazy {
        val language = getString(R.string.language)
        // Osobny na każdy język, bo trzyma otwartą fiszkę i quiz z gotowymi tekstami.
        ViewModelProvider(this, AppViewModel.factory(language))[language, AppViewModel::class.java]
    }

    override fun attachBaseContext(base: Context) = super.attachBaseContext(base.inChosenLanguage())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { AnatotekaTheme { AnatotekaRoot(vm, ::changeLanguage) } }
    }

    override fun onResume() {
        super.onResume()
        vm.onResume()
    }

    private fun changeLanguage(code: String) {
        (application as AnatotekaApp).settings.language = code
        // Od Androida 13 system sam otwiera ekran od nowa.
        if (Build.VERSION.SDK_INT < 33) recreate()
    }
}
