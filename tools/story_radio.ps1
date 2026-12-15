# Generate the in-world radio edit using the installed Windows speech voices.
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path "$PSScriptRoot/../data/story" | Out-Null
Add-Type -AssemblyName System.Speech
$voice = [System.Speech.Synthesis.SpeechSynthesizer]::new()
$lines = [ordered]@{
 morning = "Good morning, New Avalon! Traffic's backed up on the waterfront."
 goat = "Somebody's lost a goat on Route Six. For once, the traffic report has a scapegoat."
 vote = "And apparently we're voting on another parking garage."
 echo = "This is Union wireless, July seventh, nineteen twenty eight. Number seven is running one hour late. Passengers, please remember your names."
 green = "From the Green this morning, the old market will stay in public hands. First stall goes to the fishmongers."
 vale = "Vale's first affordable apartments open today. The last stall on the Green has packed up for good."
 mayor = "The mayor's neighborhood works program has broken ground. Come down to the Green and bring a shovel."
 bridge = "Union wireless to Avalon. We can hear you, both sides of the century. Welcome home."
}
$tempWave = Join-Path $env:TEMP ("avalon-" + [guid]::NewGuid() + ".wav")
try {
 foreach ($key in $lines.Keys) {
  $voice.SelectVoice($(if ($key -in "echo","bridge"){"Microsoft David Desktop"}else{"Microsoft Zira Desktop"}))
  $voice.Rate = if ($key -eq "echo") {-1} else {1}
  $voice.SetOutputToWaveFile($tempWave)
  $voice.Speak($lines[$key])
  $voice.SetOutputToNull()
  $filter = if ($key -in "echo","bridge") {"highpass=f=450,lowpass=f=2400,acrusher=bits=10:mix=0.24,aecho=0.8:0.8:68:0.25,volume=1.5"} else {"highpass=f=140,lowpass=f=6500,volume=1.3"}
  ffmpeg -loglevel error -y -i $tempWave -af $filter -ar 22050 -ac 1 "$PSScriptRoot/../data/story/$key.wav"
  if ($LASTEXITCODE -ne 0) {throw "Audio conversion failed"}
 }
} finally {
 $voice.Dispose()
 if (Test-Path -LiteralPath $tempWave) {Remove-Item -LiteralPath $tempWave}
}
