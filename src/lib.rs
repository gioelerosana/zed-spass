use zed_extension_api::{self as zed, LanguageServerId, Result};

/// The language server is a dependency-free Python script, embedded here and
/// written into the extension's work directory when Zed asks for it.
const SERVER_SOURCE: &str = include_str!("../server/spass_lsp.py");
const SERVER_FILE: &str = "spass_lsp.py";

struct SpassExtension;

impl zed::Extension for SpassExtension {
    fn new() -> Self {
        SpassExtension
    }

    fn language_server_command(
        &mut self,
        _language_server_id: &LanguageServerId,
        worktree: &zed::Worktree,
    ) -> Result<zed::Command> {
        let python = worktree
            .which("python3")
            .ok_or_else(|| "python3 not found in PATH".to_string())?;
        std::fs::write(SERVER_FILE, SERVER_SOURCE)
            .map_err(|e| format!("failed to write {SERVER_FILE}: {e}"))?;
        let server_path = std::env::current_dir()
            .map_err(|e| format!("failed to get work directory: {e}"))?
            .join(SERVER_FILE);
        Ok(zed::Command {
            command: python,
            args: vec![server_path.to_string_lossy().into_owned()],
            env: Default::default(),
        })
    }
}

zed::register_extension!(SpassExtension);
