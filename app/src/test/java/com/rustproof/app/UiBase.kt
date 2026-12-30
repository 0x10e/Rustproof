package com.rustproof.app

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createAndroidComposeRule
import com.github.takahirom.roborazzi.captureScreenRoboImage
import org.junit.Before
import org.junit.Rule
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [36], qualifiers = "tr-rTR-w411dp-h891dp-xhdpi")
abstract class UiBase {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    @Before fun reset() { rule.runOnUiThread { Nav.stack.clear(); Nav.tab = Tab.TODAY; Nav.toast = null; Nav.askWeight = false } }
    fun sample(theme: ThemeMode) { rule.runOnUiThread { Store.loadSample(); Store.update { it.copy(settings = it.settings.copy(theme = theme)) } }; settle() }
    fun settle(ms: Long = 1200) { rule.mainClock.advanceTimeBy(ms); rule.waitForIdle() }
    fun tap(t: String) { rule.onAllNodes(hasText(t) and hasClickAction()).onFirst().let { n -> runCatching { n.performScrollTo() }; n.performClick() }; settle() }
    fun desc(t: String) { rule.onAllNodesWithContentDescription(t).onFirst().performClick(); settle() }
    fun see(t: String) = rule.onAllNodesWithText(t, substring = true).onFirst().assertExists()
    fun gone(t: String) = rule.onAllNodesWithText(t, substring = true).assertCountEquals(0)
    @OptIn(com.github.takahirom.roborazzi.ExperimentalRoborazziApi::class)
    fun shot(n: String) { settle(300); captureScreenRoboImage("../.shots/$n.png") }
}
