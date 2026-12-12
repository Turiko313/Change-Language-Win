using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]
[assembly: AssemblyInformationalVersion("1.0.0")]
[assembly: AssemblyProduct("Windows Settings Changer")]

class Launcher {
    [STAThread]
    static int Main(string[] args) {
        try {
            var info = new ProcessStartInfo();
            info.FileName = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe");
            info.UseShellExecute = false;
            info.CreateNoWindow = true;
            info.EnvironmentVariables["WSC_FILE"] = Assembly.GetExecutingAssembly().Location;
            string mode = args.Length == 1 && args[0] == "--test" ? " -Smoke" : "";
            info.Arguments = "-NoProfile -STA -Command \"try { $a=[Reflection.Assembly]::LoadFile($env:WSC_FILE); " +
                "$r=New-Object IO.StreamReader($a.GetManifestResourceStream('Settings')); " +
                "& ([scriptblock]::Create($r.ReadToEnd()))" + mode +
                " } catch { Add-Type -AssemblyName System.Windows.Forms; [Windows.Forms.MessageBox]::Show($_.ToString()); exit 1 }\"";
            using (var process = Process.Start(info)) {
                process.WaitForExit();
                return process.ExitCode;
            }
        } catch (Exception e) {
            MessageBox.Show(e.Message, "Windows Settings Changer");
            return 1;
        }
    }
}
