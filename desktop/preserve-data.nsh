; Tauri's optional data cleanup recursively removes the entire library.
; Do not let a generic uninstall confirmation authorize paper deletion.
!macro NSIS_HOOK_PREUNINSTALL
  ${If} $DeleteAppDataCheckboxState = 1
    MessageBox MB_OK|MB_ICONEXCLAMATION "OpenPaper keeps your papers and settings. Uncheck Delete app data and run uninstall again. To remove a saved API key, clear its configuration in OpenPaper first." /SD IDOK
    Abort
  ${EndIf}
!macroend
