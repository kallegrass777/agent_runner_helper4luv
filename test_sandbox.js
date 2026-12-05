const GeminiSandbox = require('./gemini_sandbox');

const sandbox = new GeminiSandbox({ workspaceDir: __dirname });

console.log('Test 1: Running safe command inside sandbox...');
const res1 = sandbox.run('echo "Hello from Gemini Sandbox!" && pwd');
console.log('Result 1:', res1);

console.log('Test 2: Testing file write isolation...');
const res2 = sandbox.run('touch ./sandbox_test_file.txt && ls -la ./sandbox_test_file.txt');
console.log('Result 2:', res2);

console.log('Test 3: Testing security isolation (trying to read sensitive system files outside bind mounts)...');
const res3 = sandbox.run('cat /etc/shadow || echo "Access denied/isolated successfully"');
console.log('Result 3:', res3);
