const test = require('node:test');
const assert = require('node:assert');
const http = require('http');
const fs = require('fs');
const path = require('path');
const AdvancedLocalAgent = require('./local_agent.js');

test('AdvancedLocalAgent - Language Detection', () => {
    const agent = new AdvancedLocalAgent();
    assert.strictEqual(agent.detectLanguage('Hallo, wie geht es dir?'), 'de');
    assert.strictEqual(agent.detectLanguage('Hello, how are you doing today?'), 'en');
});

test('AdvancedLocalAgent - Tools Execution', () => {
    const agent = new AdvancedLocalAgent();
    
    // List Directory
    const listResult = agent.toolListDir('.');
    assert.ok(typeof listResult === 'string');
    assert.ok(listResult.includes('local_agent.js'));

    // Read File (with enough lines to include class definition)
    const readResult = agent.toolReadFile('local_agent.js', 50);
    assert.ok(typeof readResult === 'string');
    assert.ok(readResult.includes('AdvancedLocalAgent'));

    // Run Command
    const cmdResult = agent.toolRunCommand('echo "test-output-xyz"');
    assert.strictEqual(cmdResult, 'test-output-xyz');

    // Grep Search
    const grepResult = agent.toolGrepSearch('AdvancedLocalAgent');
    assert.ok(typeof grepResult === 'string');
    assert.ok(grepResult.includes('local_agent.js'));

    // Write File
    const writeResult = agent.toolWriteFile('test_output_temp.txt', 'hello test content');
    assert.ok(writeResult.includes('Successfully wrote'));
    const readWritten = agent.toolReadFile('test_output_temp.txt');
    assert.strictEqual(readWritten, 'hello test content');
    fs.unlinkSync(path.join(__dirname, 'test_output_temp.txt'));

    // Todo Manager
    const todoAddRes = agent.toolAddTodo('Test Agent Feature');
    assert.ok(todoAddRes.includes('Added todo'));
    const todoListRes = agent.toolListTodos();
    assert.ok(todoListRes.includes('Test Agent Feature'));
    const todoDoneRes = agent.toolCompleteTodo(1);
    assert.ok(todoDoneRes.includes('Completed todo'));

    // Sandbox Eval
    const evalRes = agent.toolEval('2 + 40');
    assert.ok(evalRes.includes('42'));

    // Memory Search
    const memSearchRes = agent.toolSearchMemory('AdvancedLocalAgent');
    assert.ok(typeof memSearchRes === 'string');

    // Git Status
    const gitStatusRes = agent.toolGitStatus();
    assert.ok(typeof gitStatusRes === 'string');
});

test('AdvancedLocalAgent - Prompt Processing & Model Switching', async () => {
    const agent = new AdvancedLocalAgent();

    // Model Switch Valid (heavy)
    const resModelValid = await agent.processPrompt('model heavy');
    assert.ok(resModelValid.includes('heavy'));
    assert.strictEqual(agent.currentModelKey, 'heavy');

    // Model Switch Valid (balanced / Llama 3)
    const resModelBalanced = await agent.processPrompt('model balanced');
    assert.ok(resModelBalanced.includes('balanced'));
    assert.strictEqual(agent.currentModelKey, 'balanced');

    // Model Switch Invalid
    const resModelInvalid = await agent.processPrompt('model non-existent');
    assert.ok(resModelInvalid.includes('Invalid') || resModelInvalid.includes('Ungültiger'));

    // Status check in German
    const resStatusDe = await agent.processPrompt('Wie ist dein Status?');
    assert.ok(resStatusDe.includes('Erweiterter Lokaler Agent Status') || resStatusDe.includes('Status'));

    // Ensemble query
    const resEnsemble = await agent.processPrompt('ensemble test query');
    assert.ok(resEnsemble.includes('Ensemble'));

    // Grep search via prompt
    const resGrep = await agent.processPrompt('suche AdvancedLocalAgent');
    assert.ok(resGrep.includes('Tool Execution') || resGrep.includes('local_agent.js'));
});

test('AdvancedLocalAgent - HTTP Server & API Endpoints', async () => {
    const agent = new AdvancedLocalAgent();
    const testPort = 3998;

    // Start server programmatically and keep reference to close it
    const server = agent.startServer(testPort);

    // Give server a moment to bind
    await new Promise(resolve => setTimeout(resolve, 300));

    const makeRequest = (method, path, headers, body) => {
        return new Promise((resolve, reject) => {
            const req = http.request({
                hostname: '127.0.0.1',
                port: testPort,
                path: path,
                method: method,
                headers: headers
            }, (res) => {
                let data = '';
                res.on('data', chunk => { data += chunk; });
                res.on('end', () => {
                    resolve({ statusCode: res.statusCode, body: data });
                });
            });
            req.on('error', reject);
            if (body) req.write(body);
            req.end();
        });
    };

    try {
        // Unauthorized request (missing token)
        let res = await makeRequest('GET', '/api/status', {});
        assert.strictEqual(res.statusCode, 401);

        // Authorized request with token
        res = await makeRequest('GET', '/api/status', { 'x-agent-token': agent.authToken });
        assert.strictEqual(res.statusCode, 200);
        const statusData = JSON.parse(res.body);
        assert.strictEqual(statusData.status, 'online');

        // Chat POST request
        res = await makeRequest('POST', '/api/chat', { 
            'x-agent-token': agent.authToken,
            'Content-Type': 'application/json'
        }, JSON.stringify({ prompt: 'status' }));
        assert.strictEqual(res.statusCode, 200);
        const chatData = JSON.parse(res.body);
        assert.ok(chatData.response.includes('Status') || chatData.response.includes('Agent'));

        // Secure E2EE Chat POST request (/api/secure-chat with AES-256-GCM)
        const encryptedReq = agent.encryptPayload({ prompt: 'status' });
        res = await makeRequest('POST', '/api/secure-chat', {
            'x-agent-token': agent.authToken,
            'Content-Type': 'application/json'
        }, JSON.stringify(encryptedReq));
        assert.strictEqual(res.statusCode, 200);
        const encryptedRes = JSON.parse(res.body);
        const decryptedRes = agent.decryptPayload(encryptedRes);
        assert.ok(decryptedRes.response.includes('Status') || decryptedRes.response.includes('Agent'));
    } finally {
        // Ensure server is closed
        await new Promise(resolve => server.close(resolve));
    }
});

test('AdvancedLocalAgent - Self-Modification & Integrity Protection', () => {
    const agent = new AdvancedLocalAgent();
    assert.ok(agent.agentHash);
    assert.ok(fs.existsSync(agent.checksumFile));

    const agentFilePath = path.join(__dirname, 'local_agent.js');
    const originalContent = fs.readFileSync(agentFilePath, 'utf8');
    try {
        // Tamper with local_agent.js
        fs.writeFileSync(agentFilePath, originalContent + '\n// tampering comment', 'utf8');
        
        // Without override should throw
        assert.throws(() => {
            new AdvancedLocalAgent();
        }, /Unauthorized external modification/);

        // With master override should succeed and update checksum
        process.env.GEMINI_MASTER_OVERRIDE = 'authorized';
        const overriddenAgent = new AdvancedLocalAgent();
        assert.ok(overriddenAgent.agentHash);
        delete process.env.GEMINI_MASTER_OVERRIDE;

        // Test self-modification tool
        const selfModRes = agent.toolSelfModify(originalContent);
        assert.ok(selfModRes.includes('Successfully self-modified'));
    } finally {
        fs.writeFileSync(agentFilePath, originalContent, 'utf8');
        // Re-initialize checksum for original content
        const agentRestored = new AdvancedLocalAgent();
    }
});

test('AdvancedLocalAgent - Secure Single-Process AI Chat', async () => {
    const agent = new AdvancedLocalAgent();
    const secureRes = await agent.toolSecureAIChat('status');
    assert.ok(typeof secureRes === 'string');
    assert.ok(secureRes.includes('Secure Single-Process AI Chat'));

    const promptRes = await agent.processPrompt('secure-chat status');
    assert.ok(promptRes.includes('Secure Single-Process AI Chat'));
});

test('AdvancedLocalAgent - Wellbeing Media Generator', async () => {
    const agent = new AdvancedLocalAgent();
    const mediaRes = agent.toolCreateWellbeingMedia('ambient');
    assert.ok(typeof mediaRes === 'string');
    assert.ok(mediaRes.includes('Personalized Wellbeing Soundscape'));

    const artRes = agent.toolCreateWellbeingMedia('visual art');
    assert.ok(artRes.includes('Generative Wellbeing Visual Art'));

    const promptRes = await agent.processPrompt('wellness relax');
    assert.ok(promptRes.includes('Personalized Wellbeing Soundscape'));
});

test('AdvancedLocalAgent - System Diagnostics & Health Check', async () => {
    const agent = new AdvancedLocalAgent();
    const diagRes = agent.toolDiagnostics();
    assert.ok(typeof diagRes === 'string');
    assert.ok(diagRes.includes('System & Agent Diagnostics Report'));

    const promptDiag = await agent.processPrompt('diagnostics');
    assert.ok(promptDiag.includes('System & Agent Diagnostics Report'));
});

test('AdvancedLocalAgent - Normal User Question & Smart Answer Handling', async () => {
    const agent = new AdvancedLocalAgent();

    // Test German normal user question about AI
    const ansDe = await agent.processPrompt('Was ist Künstliche Intelligenz und wie funktioniert sie?');
    assert.ok(typeof ansDe === 'string');
    assert.ok(ansDe.includes('Künstliche Intelligenz') || ansDe.includes('KI'));

    // Test English normal user question about JavaScript
    const ansEn = await agent.processPrompt('Can you explain how JavaScript asynchronous execution works?');
    assert.ok(typeof ansEn === 'string');
    assert.ok(ansEn.includes('JavaScript') || ansEn.includes('Expert'));
});

test('AdvancedLocalAgent - Positive Coding Tutor & Learning UX', async () => {
    const agent = new AdvancedLocalAgent();

    const tutorResDe = await agent.processPrompt('lernen javascript');
    assert.ok(typeof tutorResDe === 'string');
    assert.ok(tutorResDe.includes('Positiver Coding-Tutor') || tutorResDe.includes('Lern-Session'));

    const tutorResEn = await agent.processPrompt('tutor nodejs');
    assert.ok(typeof tutorResEn === 'string');
    assert.ok(tutorResEn.includes('Positive Coding Tutor') || tutorResEn.includes('Learning Session'));
});





