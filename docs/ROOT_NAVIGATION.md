# Home and Library re-selection

Every dot. app with a top-level Home, Library, Watch, or equivalent landing
destination must make it easy to return there. An app logo that acts as a
navigation control should have the same destination as Home. A decorative
logo can stay decorative in apps with no applicable navigation.

- First activation from another tab selects Home as usual and restores that
  destination's browsing state. Other tabs keep their own history.
- Activate the already-selected Home or Library again to return to its root
  and scroll the main content to the top. In a flat library that means the top
  of its list. On a detail or filtered subview, show the primary landing view.
- Handle ordinary activation. Users can tap twice in a row or reselect a tab
  after it has been active for a while. Use the native re-selection callback
  where available. Give a Home logo a real button or link with a localized
  accessible name and keyboard activation. Do not add a timed double-click
  recognizer to native tabs.
- Leave the system Back behavior intact. Preserve playback and position,
  saved data, user preferences, and work in progress. A modal with unsaved
  work follows its existing save or dismissal flow.
- Verify the first selection, re-selection from a deep or scrolled position,
  repeated activation at root, keyboard or assistive activation where
  supported, and preservation of playback or edits. For split views, check
  both compact and expanded layouts.

Apple's UIKit delegate reports hits on the already-selected controller.
Android's Material navigation callback explicitly identifies re-selection.
Use the platform event to implement the dot. reset behavior.

- [Apple UIKit tab selection delegate](https://developer.apple.com/documentation/uikit/uitabbarcontrollerdelegate/tabbarcontroller(_:didselect:))
- [Apple Human Interface Guidelines for tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars)
- [Android Material re-selection callback](https://developer.android.com/reference/com/google/android/material/navigation/NavigationBarView.OnItemReselectedListener)
- [Android navigation and multiple back stacks](https://developer.android.com/guide/navigation/backstack/multi-back-stacks)
