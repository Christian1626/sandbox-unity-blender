using System;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

/// Keys of the spells, changed in the game like in World of Warcraft: K, the mouse on a spell, the new key. Kept from one launch to the next.
/// 0 to 7 are the spells of the orc in the order of Sorts, 8 and 9 the beam and the heal of the Widow. Each hero has his own keys: both may use the same one.
public static class Raccourcis
{
    public const int ORC = 8, RAYON = 8, SOIN = 9, TOUS = 10; const string CASE = "raccourcis";
    static readonly Key[] ORIGINE = { Key.Digit1, Key.Digit2, Key.Digit3, Key.Space, Key.Digit4, Key.Digit5, Key.Digit7, Key.Digit6, Key.None, Key.H };   // the beam has the left click, a key is a bonus
    /// Used by the game itself. A and E (Q and E here, named after a US keyboard) are not in the list: the arrows and the mouse turn too, so a spell may take them.
    static readonly Key[] PRISES = { Key.W, Key.A, Key.S, Key.D, Key.UpArrow, Key.DownArrow, Key.LeftArrow, Key.RightArrow, Key.LeftShift, Key.RightShift, Key.LeftMeta, Key.RightMeta, Key.V, Key.B, Key.N, Key.L, Key.F, Key.T, Key.G, Key.J, Key.P, Key.C, Key.Tab, Key.PageUp, Key.PageDown };
    static readonly Key[] touches = (Key[])ORIGINE.Clone();
    /// The player is changing the keys: no spell leaves, the hero stands still.
    public static bool Regle { get; private set; }
    public static string Avis { get; private set; }

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Lire()
    {
        Regle = false; Origine(); var lues = PlayerPrefs.GetString(CASE).Split(','); for (int i = 0; i < Mathf.Min(lues.Length, TOUS); i++) if (Enum.TryParse(lues[i], out Key t) && Enum.IsDefined(typeof(Key), t)) touches[i] = t;
    }
    /// Back to the first keys, without saving: also for the test bench, which presses them.
    public static void Origine() => ORIGINE.CopyTo(touches, 0);
    static void Garder() { PlayerPrefs.SetString(CASE, string.Join(",", touches)); PlayerPrefs.Save(); }

    static bool Veuve => Orc.I && Orc.I.veuve;
    /// The heal can be tried on the orc, as long as none of his own spells has its key.
    static bool Actif(int i) => Veuve ? i >= ORC : i < ORC || i == SOIN && Array.IndexOf(touches, touches[SOIN], 0, ORC) < 0;
    public static bool Prend(Key t) { for (int i = 0; i < TOUS; i++) if (touches[i] == t && Actif(i)) return true; return false; }
    public static bool Tenue(int i) => !Regle && Keyboard.current != null && touches[i] != Key.None && Actif(i) && Keyboard.current[touches[i]].isPressed;
    public static bool Appuyee(int i) => Tenue(i) && Keyboard.current[touches[i]].wasPressedThisFrame;
    /// The spell of the orc asked for in this frame, -1 for none.
    public static int Sort() { for (int i = 0; i < ORC; i++) if (Appuyee(i)) return i; return -1; }

    public static string Nom(int i) => i == RAYON && touches[i] == Key.None ? "Clic" : Nom(touches[i]) is var s && s.Length > 9 ? s[..9] : s;
    static string Nom(Key t)
    {
        if (t == Key.None) return "–"; if (t == Key.Space) return "Esp"; if (t is >= Key.Digit1 and <= Key.Digit0) return ((t - Key.Digit1 + 1) % 10).ToString();   // a French keyboard would say & é "
        var s = Keyboard.current?[t].displayName; if (string.IsNullOrEmpty(s)) s = t.ToString(); return s.ToUpper();
    }

    public static void Basculer() { Regle = !Regle; Avis = null; }
    /// One frame of the change. sous: the spell under the mouse, -1 for none.
    public static void Regler(Keyboard k, int sous)
    {
        if (k == null) return; Key t = Key.None; foreach (var x in k.allKeys) if (x != null && x.wasPressedThisFrame) { t = x.keyCode; break; }
        if (t == Key.None) return; if (t is Key.Escape or Key.K) { Basculer(); return; }
        if (t == Key.Backspace) { Origine(); Garder(); Avis = "Touches d'origine remises"; return; }
        if (sous < 0) { Avis = "Pose d'abord la souris sur un sort"; return; }
        if (PRISES.Contains(t) || (k.FindKeyOnCurrentKeyboardLayout("m") ?? k.mKey) == k[t]) { Avis = $"{Nom(t)} sert déjà au jeu"; return; }
        int de = sous < ORC ? 0 : ORC, fin = sous < ORC ? ORC : TOUS; for (int i = de; i < fin; i++) if (i != sous && touches[i] == t) touches[i] = touches[sous];   // the other spell takes the old key: none is left without one
        touches[sous] = t; Garder(); Avis = $"{Sorts.NOMS[sous]} : {Nom(t)}";
    }
}
