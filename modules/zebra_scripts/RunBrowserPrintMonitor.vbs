Set WshShell = CreateObject("WScript.Shell")
browserPath = WshShell.ExpandEnvironmentStrings("%ProgramFiles(x86)%") & "\Zebra Technologies\Zebra Browser Print\browserprint.bat"
WshShell.Run "cmd /c """ & browserPath & """", 0, False
