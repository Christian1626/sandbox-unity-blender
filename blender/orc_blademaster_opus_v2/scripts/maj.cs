if (UnityEditor.EditorApplication.isPlaying) return "PLAY";
UnityEditor.AssetDatabase.Refresh(); return "ok " + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + " dirty=" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().isDirty;
