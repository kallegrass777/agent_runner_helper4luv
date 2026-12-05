/**
 * Gemini CLI Secure Sandbox Module
 * Uses bubblewrap (bwrap) to isolate shell execution, protecting the host system.
 */

const { execFileSync } = require('child_process');
const path = require('path');
const fs = require('fs');

class GeminiSandbox {
    constructor(options = {}) {
        this.workspaceDir = options.workspaceDir || process.cwd();
        this.tmpDir = options.tmpDir || '/tmp';
        this.enableNetwork = options.enableNetwork || false;
    }

    run(command) {
        const bwrapArgs = [
            '--unshare-user',
            '--unshare-pid',
            '--unshare-ipc',
        ];

        if (!this.enableNetwork) {
            bwrapArgs.push('--unshare-net');
        }

        bwrapArgs.push(
            '--dev', '/dev',
            '--proc', '/proc',
            '--ro-bind', '/usr', '/usr',
            '--ro-bind', '/lib', '/lib',
            '--ro-bind', '/lib64', '/lib64',
            '--ro-bind', '/bin', '/bin',
            '--ro-bind', '/etc/resolv.conf', '/etc/resolv.conf',
            '--dir', '/tmp',
            '--dir', '/home/kallegrass',
            '--bind', this.workspaceDir, this.workspaceDir,
            '--chdir', this.workspaceDir,
            '--',
            '/bin/bash', '-c', command
        );
        
        try {
            const output = execFileSync('bwrap', bwrapArgs, { encoding: 'utf8', timeout: 15000 });
            return { success: true, output: output.trim() };
        } catch (err) {
            return { 
                success: false, 
                error: err.message, 
                stdout: err.stdout ? err.stdout.toString().trim() : '',
                stderr: err.stderr ? err.stderr.toString().trim() : ''
            };
        }
    }
}

module.exports = GeminiSandbox;
