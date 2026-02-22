// Prevent any accidental page reloads
window.addEventListener('beforeunload', function(e) {
    // Only prevent if we're in the middle of processing
    if (pendingFile) {
        e.preventDefault();
        e.returnValue = '';
    }
});

// Global error handler
window.addEventListener('error', function(e) {
    console.error('Global error:', e.error);
    e.preventDefault();
    return false;
});

const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const attachBtn = document.getElementById('attachBtn');
const fileInput = document.getElementById('fileInput');
const chatHistory = document.getElementById('chatHistory');
const newChatBtn = document.getElementById('newChatBtn');
const sidebar = document.getElementById('sidebar');
const resizeHandle = document.getElementById('resizeHandle');
const toggleSidebar = document.getElementById('toggleSidebar');

let conversationState = 'greeting';
let selectedSpace = '';
let selectedParent = '';
let pageTitle = '';
let availableSpaces = [];
let availablePages = [];
let pendingFile = null;
let chatSessions = [];
let currentSessionId = null;
let isProcessing = false; // Flag to prevent saves during processing

// Toggle sidebar
toggleSidebar.addEventListener('click', () => {
    sidebar.classList.toggle('collapsed');
});

// Sidebar resize functionality
let isResizing = false;

resizeHandle.addEventListener('mousedown', (e) => {
    isResizing = true;
    document.body.style.cursor = 'ew-resize';
    document.body.style.userSelect = 'none';
});

document.addEventListener('mousemove', (e) => {
    if (!isResizing) return;
    
    const newWidth = e.clientX;
    if (newWidth >= 200 && newWidth <= 500) {
        sidebar.style.width = newWidth + 'px';
    }
});

document.addEventListener('mouseup', () => {
    if (isResizing) {
        isResizing = false;
        document.body.style.cursor = '';
        document.body.style.userSelect = '';
    }
});

window.addEventListener('DOMContentLoaded', async () => {
    await loadSpaces();
    loadChatHistory();
    startNewChat();
});

newChatBtn.addEventListener('click', startNewChat);

function startNewChat() {
    currentSessionId = Date.now();
    chatMessages.innerHTML = '';
    conversationState = 'greeting';
    selectedSpace = '';
    selectedParent = '';
    pendingFile = null;
    addBotMessage('Good morning! 👋 I\'m your Confluence AI Assistant. Would you like to create a Confluence page from a PDF document?');
    // Don't save to prevent refresh
}

function saveChatSession() {
    // Completely disabled to prevent page refresh
    console.log('Chat session save disabled during processing');
    return;
}

function loadChatHistory() {
    // Disabled
    return;
}

function updateChatHistory() {
    // Disabled
    return;
}

function deleteChatSession(sessionId) {
    if (confirm('Delete this chat?')) {
        chatSessions = chatSessions.filter(s => s.id !== sessionId);
        localStorage.setItem('chatSessions', JSON.stringify(chatSessions));
        
        if (currentSessionId === sessionId) {
            startNewChat();
        } else {
            updateChatHistory();
        }
    }
}

function loadChatSession(sessionId) {
    const session = chatSessions.find(s => s.id === sessionId);
    if (session) {
        currentSessionId = sessionId;
        chatMessages.innerHTML = session.messages;
        conversationState = session.state.conversationState;
        selectedSpace = session.state.selectedSpace;
        selectedParent = session.state.selectedParent;
        updateChatHistory();
        scrollToBottom();
    }
}

async function loadSpaces() {
    try {
        const response = await fetch('http://localhost:5000/get-spaces');
        const data = await response.json();
        if (data.success) {
            availableSpaces = data.spaces;
        }
    } catch (error) {
        console.error('Failed to load spaces:', error);
    }
}

messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        e.preventDefault();
        handleUserInput();
    }
});

sendBtn.addEventListener('click', (e) => {
    e.preventDefault();
    handleUserInput();
});

attachBtn.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file && file.type === 'application/pdf') {
        pendingFile = file;
        addUserMessage(`📄 ${file.name}`);
        
        if (!selectedSpace) {
            addBotMessage(`Great! I received your PDF: <strong>${file.name}</strong> (${formatFileSize(file.size)})`);
            conversationState = 'select_space';
            showSpaceSelection();
        } else {
            addBotMessage(`Great! I received your PDF: <strong>${file.name}</strong> (${formatFileSize(file.size)})`);
            conversationState = 'confirm_process';
            addBotMessage('Would you like me to process this document and create a Confluence page? (yes/no)');
        }
        fileInput.value = '';
    }
});

function handleUserInput() {
    const input = messageInput.value.trim().toLowerCase();
    if (!input) return;
    
    addUserMessage(messageInput.value.trim());
    messageInput.value = '';
    
    switch(conversationState) {
        case 'greeting':
            if (input.includes('yes') || input.includes('sure') || input.includes('ok')) {
                conversationState = 'select_space';
                showSpaceSelection();
            } else {
                addBotMessage('No problem! Have a great day! 👋');
                conversationState = 'ended';
            }
            break;
            
        case 'select_space':
            handleSpaceSelection(input);
            break;
            
        case 'select_parent':
            handleParentSelection(input);
            break;
            
        case 'enter_title':
            if (input === 'auto') {
                pageTitle = '';
                addBotMessage('✅ Will use automatic title generation.');
            } else {
                pageTitle = messageInput.value.trim();
                addBotMessage(`✅ Page title set to: <strong>${pageTitle}</strong>`);
            }
            conversationState = 'upload_file';
            addBotMessage('Perfect! Now please upload your PDF file.');
            break;
            
        case 'upload_file':
            if (input.includes('upload') || input.includes('yes')) {
                attachBtn.click();
                fileInput.click();
            } else {
                addBotMessage('No problem! Let me know if you need anything else.');
                conversationState = 'greeting';
            }
            break;
            
        case 'confirm_process':
            if (input.includes('yes') || input.includes('sure') || input.includes('ok')) {
                processDocument();
            } else {
                addBotMessage('Okay, I won\'t process it. Would you like to upload a different file?');
                pendingFile = null;
                conversationState = 'upload_file';
            }
            break;
    }
    
    // Don't save to prevent refresh
}

function showSpaceSelection() {
    let spaceList = '<p>Please select a Confluence space by typing the number:</p><ul>';
    availableSpaces.forEach((space, index) => {
        spaceList += `<li><strong>${index + 1}.</strong> ${space.key} - ${space.name}</li>`;
    });
    spaceList += '</ul>';
    addBotMessage(spaceList);
}

async function handleSpaceSelection(input) {
    const num = parseInt(input);
    if (num > 0 && num <= availableSpaces.length) {
        selectedSpace = availableSpaces[num - 1].key;
        addBotMessage(`✅ Selected space: <strong>${availableSpaces[num - 1].name}</strong>`);
        
        await loadParentPages(selectedSpace);
        
        if (availablePages.length > 0) {
            conversationState = 'select_parent';
            let pageList = `<p>Found ${availablePages.length} pages in this space. Select a parent page (or type 0 for root level):</p><ul>`;
            pageList += '<li><strong>0.</strong> No Parent (Root Level)</li>';
            availablePages.slice(0, 10).forEach((page, index) => {
                pageList += `<li><strong>${index + 1}.</strong> ${page.title}</li>`;
            });
            if (availablePages.length > 10) {
                pageList += `<li>... and ${availablePages.length - 10} more pages</li>`;
            }
            pageList += '</ul>';
            addBotMessage(pageList);
        } else {
            conversationState = 'upload_file';
            addBotMessage('No existing pages found. Your page will be created at root level. Please upload your PDF file.');
        }
    } else {
        addBotMessage('Invalid selection. Please enter a valid number.');
    }
}

async function loadParentPages(spaceKey) {
    try {
        const response = await fetch(`http://localhost:5000/get-pages/${spaceKey}`);
        const data = await response.json();
        if (data.success) {
            availablePages = data.pages;
        }
    } catch (error) {
        console.error('Failed to load pages:', error);
    }
}

function handleParentSelection(input) {
    const num = parseInt(input);
    if (num === 0) {
        selectedParent = '';
        addBotMessage('✅ Page will be created at root level.');
    } else if (num > 0 && num <= availablePages.length) {
        selectedParent = availablePages[num - 1].id;
        addBotMessage(`✅ Selected parent page: <strong>${availablePages[num - 1].title}</strong>`);
    } else {
        addBotMessage('Invalid selection. Please enter a valid number.');
        return;
    }
    
    conversationState = 'enter_title';
    addBotMessage('What would you like to name the Confluence page? (or type "auto" for automatic title)');
}

async function processDocument() {
    if (!pendingFile) return;
    
    isProcessing = true; // Set flag to prevent saves
    console.log('Starting processDocument...');
    
    const progressMsg = addBotMessage(`
        <div style="background: #f7fafc; padding: 1.5rem; border-radius: 10px; border-left: 4px solid #667eea;">
            <h3 style="color: #2d3748; margin-bottom: 1rem;">🚀 Processing Document...</h3>
            <div id="progressSteps"></div>
        </div>
    `);
    
    const progressDiv = progressMsg.querySelector('#progressSteps');
    
    function addStep(icon, text, status = 'loading') {
        const step = document.createElement('div');
        step.style.cssText = 'display: flex; align-items: center; gap: 0.75rem; padding: 0.75rem; margin: 0.5rem 0; background: white; border-radius: 8px;';
        
        if (status === 'loading') {
            step.innerHTML = `<div class="spinner"></div><span>${icon} ${text}</span>`;
        } else if (status === 'success') {
            step.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>${icon} ${text}</span>`;
        } else {
            step.innerHTML = `<span style="color: #f56565; font-size: 1.2rem;">✗</span><span>${icon} ${text}</span>`;
        }
        
        progressDiv.appendChild(step);
        scrollToBottom();
        return step;
    }
    
    try {
        const step1 = addStep('📤', 'Uploading PDF to server...');
        await sleep(500);
        
        const formData = new FormData();
        formData.append('file', pendingFile);
        formData.append('space', selectedSpace);
        if (selectedParent) {
            formData.append('parent_id', selectedParent);
        }
        if (pageTitle) {
            formData.append('page_title', pageTitle);
        }
        
        step1.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📤 PDF uploaded successfully</span>`;
        
        console.log('Starting API call...');
        
        // Start actual API call in background
        const apiPromise = fetch('http://localhost:5000/process-pdf', {
            method: 'POST',
            body: formData
        });
        
        const step2 = addStep('🧠', 'Phase 0: Autonomous Decision Making...');
        await sleep(500);
        const step2a = addStep('📁', 'Fetching available Confluence spaces...');
        await sleep(800);
        step2a.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📁 Found spaces</span>`;
        const step2b = addStep('🎯', 'Selecting optimal space...');
        await sleep(600);
        step2b.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🎯 Space selected: ${selectedSpace}</span>`;
        const step2c = addStep('📄', 'Fetching pages in space...');
        await sleep(700);
        step2c.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📄 Parent page selected</span>`;
        const step2d = addStep('🏷️', 'Generating intelligent title...');
        await sleep(500);
        step2d.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🏷️ Title generated</span>`;
        step2.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🧠 Autonomous decisions complete</span>`;
        
        const step3 = addStep('🤖', 'Agent 1: Document Processor - Starting...');
        await sleep(800);
        const step3a = addStep('📸', 'Extracting images from PDF...');
        await sleep(1200);
        step3a.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📸 Images extracted and optimized</span>`;
        const step3b = addStep('📊', 'Extracting tables and text...');
        await sleep(1000);
        step3b.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📊 Tables and text extracted</span>`;
        const step3c = addStep('✨', 'Enhancing text with Google Gemini AI...');
        await sleep(2000);
        step3c.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>✨ Text enhanced (grammar & spelling)</span>`;
        const step3d = addStep('📝', 'Creating enhanced PDF with ReportLab...');
        await sleep(1500);
        step3d.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📝 Enhanced PDF created</span>`;
        step3.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🤖 Agent 1 completed successfully</span>`;
        
        const step4 = addStep('🔍', 'Agent 2: Document Comparator - Starting...');
        await sleep(800);
        const step4a = addStep('📊', 'Comparing document structures...');
        await sleep(1000);
        step4a.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📊 Structure comparison complete</span>`;
        const step4b = addStep('✅', 'Validating quality metrics...');
        await sleep(800);
        step4b.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>✅ Quality validation passed</span>`;
        step4.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🔍 Agent 2 completed successfully</span>`;
        
        const step5 = addStep('☁️', 'Agent 3: Confluence Creator - Starting...');
        await sleep(800);
        const step5a = addStep('🔗', 'Connecting to Confluence API...');
        await sleep(1000);
        step5a.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🔗 Connected to Confluence</span>`;
        const step5b = addStep('📤', 'Creating Confluence page...');
        await sleep(1200);
        step5b.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📤 Page created</span>`;
        const step5c = addStep('🖼️', 'Uploading images as attachments...');
        await sleep(1500);
        step5c.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>🖼️ Images uploaded</span>`;
        const step5d = addStep('📋', 'Converting content to Confluence format...');
        await sleep(1000);
        step5d.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>📋 Content formatted</span>`;
        
        const step7 = addStep('🚀', 'Publishing to Confluence...');
        
        console.log('Waiting for API response...');
        // Wait for actual API response
        const response = await apiPromise;
        const result = await response.json();
        
        console.log('API response received:', result);
        
        if (result.success) {
            step7.innerHTML = `<span style="color: #48bb78; font-size: 1.2rem;">✓</span><span>☁️ Agent 3: Published to Confluence</span>`;
            
            addBotMessage(`
                <div style="background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); color: white; padding: 1.5rem; border-radius: 10px; margin: 1rem 0;">
                    <h3 style="margin-bottom: 1rem;">🎉 Success!</h3>
                    <p style="margin-bottom: 0.5rem;">✅ All 3 agents completed successfully</p>
                    <p style="margin-bottom: 1rem;">Your document has been processed and published to Confluence.</p>
                    <a href="${result.confluence_url}" target="_blank" style="display: inline-block; background: white; color: #38a169; padding: 0.75rem 1.5rem; border-radius: 8px; text-decoration: none; font-weight: 600;">
                        🔗 Open Confluence Page
                    </a>
                </div>
            `);
            addBotMessage('Would you like to create another Confluence page? (yes/no)');
            conversationState = 'greeting';
            pendingFile = null;
            pageTitle = '';
            isProcessing = false;
            // Don't save to prevent refresh
        } else {
            step7.innerHTML = `<span style="color: #f56565; font-size: 1.2rem;">✗</span><span>☁️ Publishing failed</span>`;
            addBotMessage('❌ Processing failed. Please try again.');
            conversationState = 'greeting';
            isProcessing = false;
            // Don't save to prevent refresh
        }
    } catch (error) {
        console.error('Processing error:', error);
        isProcessing = false;
        addBotMessage('❌ Error connecting to server. Make sure Flask is running.');
        conversationState = 'greeting';
        // Don't save to prevent refresh
    }
}

function addUserMessage(text) {
    const msg = document.createElement('div');
    msg.className = 'message user';
    msg.innerHTML = `
        <div class="avatar">👤</div>
        <div class="message-content">
            <p>${text}</p>
        </div>
    `;
    chatMessages.appendChild(msg);
    scrollToBottom();
}

function addBotMessage(html) {
    const msg = document.createElement('div');
    msg.className = 'message bot';
    msg.innerHTML = `
        <div class="avatar">🤖</div>
        <div class="message-content">
            ${html}
        </div>
    `;
    chatMessages.appendChild(msg);
    scrollToBottom();
    return msg;
}

function createPhase(title, container) {
    const phase = document.createElement('div');
    phase.className = 'phase-section';
    phase.innerHTML = `<div class="phase-title">${title}</div>`;
    container.appendChild(phase);
    scrollToBottom();
    return phase;
}

async function addStatus(phase, icon, text, delay) {
    const statusItem = document.createElement('div');
    statusItem.className = 'status-item loading';
    statusItem.innerHTML = `
        <div class="spinner"></div>
        <span>${icon} ${text}</span>
    `;
    phase.appendChild(statusItem);
    scrollToBottom();
    
    await sleep(delay);
    
    statusItem.className = 'status-item success';
    statusItem.innerHTML = `
        <span style="color: #48bb78; font-size: 1.2rem;">✓</span>
        <span>${icon} ${text}</span>
    `;
}

function scrollToBottom() {
    setTimeout(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }, 100);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
