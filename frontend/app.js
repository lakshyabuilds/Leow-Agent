document.addEventListener('DOMContentLoaded', () => {
    // API config
    const API_BASE = ''; // Same origin
    
    // State Variables
    let network = null;
    let rawOntology = { nodes: [], links: [], documents: {} };
    let userApiKey = null;
    let currentProject = 'default';
    
    // DOM Elements
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    const uploaderInput = document.getElementById('file-uploader');
    const uploadZone = document.getElementById('upload-zone');
    const uploadStatus = document.getElementById('upload-status');
    const uploadStatusText = document.getElementById('upload-status-text');
    const browseBtn = document.getElementById('browse-btn');
    const emptyStateUploadBtn = document.getElementById('empty-state-upload-btn');
    const docCountEl = document.getElementById('doc-count');
    const documentList = document.getElementById('document-list');
    
    const searchInput = document.getElementById('entity-search');
    const filterType = document.getElementById('filter-type');
    const physicsSwitch = document.getElementById('physics-switch');
    const zoomFitBtn = document.getElementById('zoom-fit-btn');
    
    const chatInput = document.getElementById('chat-input');
    const sendQueryBtn = document.getElementById('send-query-btn');
    const chatHistory = document.getElementById('chat-history');
    const tagQueries = document.querySelectorAll('.tag-query');
    
    const detailsEmpty = document.getElementById('details-view-empty');
    const detailsContent = document.getElementById('details-view-content');
    const detailsType = document.getElementById('details-type');
    const detailsName = document.getElementById('details-name');
    const detailsDesc = document.getElementById('details-desc');
    const detailsConnections = document.getElementById('details-connections');
    const detailsDocs = document.getElementById('details-docs');
    
    const byokBtn = document.getElementById('byok-btn');
    const byokModal = document.getElementById('byok-modal');
    const modalClose = document.getElementById('modal-close');
    const cancelKeyBtn = document.getElementById('cancel-key-btn');
    const saveKeyBtn = document.getElementById('save-key-btn');
    const apiKeyInput = document.getElementById('api-key-input');
    const toggleKeyVisibility = document.getElementById('toggle-key-visibility');
    
    const clearDbBtn = document.getElementById('clear-db-btn');
    const graphLoading = document.getElementById('graph-loading');
    const graphEmpty = document.getElementById('graph-empty');

    // Project Management DOM
    const projectDropdown = document.getElementById('project-dropdown');
    const newProjectBtn = document.getElementById('new-project-btn');
    const projectModal = document.getElementById('project-modal');
    const projectModalClose = document.getElementById('project-modal-close');
    const cancelProjectBtn = document.getElementById('cancel-project-btn');
    const saveProjectBtn = document.getElementById('save-project-btn');
    const projectNameInput = document.getElementById('project-name-input');

    // Minimalist Editorial Color definitions corresponding to index.css
    const COLORS = {
        Person: { background: '#26231e', border: '#a89172', highlight: { background: '#383229', border: '#dfc7a7' } },
        Organization: { background: '#1b1f26', border: '#64748b', highlight: { background: '#252d3a', border: '#cbd5e1' } },
        Agreement: { background: '#15241e', border: '#4d7c67', highlight: { background: '#20382e', border: '#a7f3d0' } },
        Asset: { background: '#2a2015', border: '#b45309', highlight: { background: '#3d2d1d', border: '#fde68a' } },
        Claim: { background: '#2c1518', border: '#be123c', highlight: { background: '#421f24', border: '#fecdd3' } },
        Event: { background: '#141b29', border: '#3b82f6', highlight: { background: '#1d2a44', border: '#dbeafe' } }
    };

    // Initialize Page
    initializeProjectSystem();
    checkApiKeyStatus();

    // Tab Navigation
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');
            
            tabBtns.forEach(b => b.classList.remove('active'));
            tabPanes.forEach(pane => pane.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(targetTab).classList.add('active');
        });
    });

    // ----------------------------------------------------
    // PROJECT / CASE FILE SYSTEM
    // ----------------------------------------------------
    async function initializeProjectSystem() {
        await loadProjectsDropdown();
        await fetchAndRenderOntology();
    }

    async function loadProjectsDropdown() {
        try {
            // Get active project
            const activeRes = await fetch(`${API_BASE}/api/projects/active`);
            const activeData = await activeRes.json();
            currentProject = activeData.active;

            // Get all projects
            const listRes = await fetch(`${API_BASE}/api/projects`);
            const listData = await listRes.json();

            projectDropdown.innerHTML = listData.projects.map(p => `
                <option value="${p}" ${p === currentProject ? 'selected' : ''}>${formatProjectDisplayName(p)}</option>
            `).join('');
        } catch (e) {
            console.error("Failed to load project switcher", e);
        }
    }

    function formatProjectDisplayName(name) {
        if (name === 'default') return 'Default Case';
        return name
            .split('-')
            .map(word => word.charAt(0).toUpperCase() + word.slice(1))
            .join(' ');
    }

    projectDropdown.addEventListener('change', async () => {
        const selectedProject = projectDropdown.value;
        try {
            graphLoading.classList.remove('hidden');
            const res = await fetch(`${API_BASE}/api/projects/active`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ active: selectedProject })
            });
            const data = await res.json();
            if (data.status === 'success') {
                currentProject = selectedProject;
                clearDetails();
                await fetchAndRenderOntology();
            }
        } catch (e) {
            console.error("Failed to switch project", e);
            alert("Error switching project cases.");
        } finally {
            graphLoading.classList.add('hidden');
        }
    });

    newProjectBtn.addEventListener('click', () => {
        projectModal.classList.remove('hidden');
        projectNameInput.focus();
    });

    projectModalClose.addEventListener('click', () => projectModal.classList.add('hidden'));
    cancelProjectBtn.addEventListener('click', () => projectModal.classList.add('hidden'));

    saveProjectBtn.addEventListener('click', async () => {
        const name = projectNameInput.value.trim();
        if (!name) {
            alert("Please enter a case name.");
            return;
        }

        try {
            const res = await fetch(`${API_BASE}/api/projects/create`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name: name })
            });
            const data = await res.json();
            if (data.status === 'success') {
                projectNameInput.value = '';
                projectModal.classList.add('hidden');
                
                // Reload project switcher & ontology
                await loadProjectsDropdown();
                clearDetails();
                await fetchAndRenderOntology();
            } else {
                alert("Error: " + data.detail);
            }
        } catch (err) {
            alert("Failed to create new case file: " + err.message);
        }
    });

    // ----------------------------------------------------
    // API KEY MANAGEMENT (BYOK)
    // ----------------------------------------------------
    async function checkApiKeyStatus() {
        try {
            const res = await fetch(`${API_BASE}/api/byok/status`);
            const data = await res.json();
            if (data.configured) {
                byokBtn.innerHTML = '<i class="fa-solid fa-key" style="color: var(--accent-bronze)"></i> <span>API Configuration</span>';
            } else {
                byokBtn.innerHTML = '<i class="fa-solid fa-triangle-exclamation" style="color: var(--tag-person-border)"></i> <span>Set API Key</span>';
            }
        } catch (e) {
            console.error("Failed to fetch API key status", e);
        }
    }

    byokBtn.addEventListener('click', () => {
        byokModal.classList.remove('hidden');
    });

    modalClose.addEventListener('click', () => byokModal.classList.add('hidden'));
    cancelKeyBtn.addEventListener('click', () => byokModal.classList.add('hidden'));
    
    toggleKeyVisibility.addEventListener('click', () => {
        const type = apiKeyInput.getAttribute('type') === 'password' ? 'text' : 'password';
        apiKeyInput.setAttribute('type', type);
        toggleKeyVisibility.innerHTML = type === 'password' ? '<i class="fa-solid fa-eye"></i>' : '<i class="fa-solid fa-eye-slash"></i>';
    });

    saveKeyBtn.addEventListener('click', async () => {
        const key = apiKeyInput.value.trim();
        if (!key) {
            alert("Please enter a valid NVIDIA API Key.");
            return;
        }

        try {
            const res = await fetch(`${API_BASE}/api/byok/save`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ api_key: key })
            });
            const data = await res.json();
            if (data.status === 'success') {
                userApiKey = key;
                apiKeyInput.value = '';
                byokModal.classList.add('hidden');
                checkApiKeyStatus();
                alert("API Configuration Updated successfully.");
            } else {
                alert("Error: " + data.detail);
            }
        } catch (err) {
            alert("Failed to save API key: " + err.message);
        }
    });

    // ----------------------------------------------------
    // INGESTION & DOCUMENT UPLOAD
    // ----------------------------------------------------
    const triggerFileBrowse = () => uploaderInput.click();
    browseBtn.addEventListener('click', triggerFileBrowse);
    emptyStateUploadBtn.addEventListener('click', triggerFileBrowse);
    
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.style.borderColor = 'var(--accent-bronze)';
        uploadZone.style.background = 'rgba(197, 168, 128, 0.01)';
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.style.borderColor = 'var(--border-color)';
        uploadZone.style.background = 'rgba(0, 0, 0, 0.15)';
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.style.borderColor = 'var(--border-color)';
        uploadZone.style.background = 'rgba(0, 0, 0, 0.15)';
        
        if (e.dataTransfer.files.length > 0) {
            handleFileUploads(e.dataTransfer.files);
        }
    });

    uploaderInput.addEventListener('change', () => {
        if (uploaderInput.files.length > 0) {
            handleFileUploads(uploaderInput.files);
        }
    });

    async function handleFileUploads(files) {
        uploadStatus.classList.remove('hidden');
        
        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            uploadStatusText.innerText = `Ingesting ${file.name} to case '${formatProjectDisplayName(currentProject)}'...`;
            
            const formData = new FormData();
            formData.append('file', file);
            if (userApiKey) {
                formData.append('api_key', userApiKey);
            }

            try {
                const res = await fetch(`${API_BASE}/api/ingest`, {
                    method: 'POST',
                    body: formData
                });
                const data = await res.json();
                if (res.status !== 200) {
                    throw new Error(data.detail || "Unknown error during ingestion");
                }
            } catch (err) {
                alert(`Error ingesting ${file.name}: ${err.message}`);
                console.error(err);
            }
        }
        
        uploadStatus.classList.add('hidden');
        uploaderInput.value = '';
        fetchAndRenderOntology();
    }

    // ----------------------------------------------------
    // ONTOLOGY DATA FETCH & RENDER
    // ----------------------------------------------------
    async function fetchAndRenderOntology() {
        graphLoading.classList.remove('hidden');
        try {
            const res = await fetch(`${API_BASE}/api/ontology`);
            rawOntology = await res.json();
            
            renderDocumentsList();
            renderGraph(rawOntology);
        } catch (e) {
            console.error("Failed to load ontology", e);
        } finally {
            graphLoading.classList.add('hidden');
        }
    }

    function renderDocumentsList() {
        const docs = Object.values(rawOntology.documents || {});
        docCountEl.innerText = docs.length;
        
        if (docs.length === 0) {
            documentList.innerHTML = '<li class="doc-item empty">No files uploaded.</li>';
            graphEmpty.classList.remove('hidden');
            return;
        }
        
        graphEmpty.classList.add('hidden');
        documentList.innerHTML = docs.map(doc => `
            <li class="doc-item">
                <div class="doc-item-header">
                    <span class="doc-item-title"><i class="fa-solid fa-file-pdf"></i> ${doc.title}</span>
                </div>
                <div class="doc-item-summary">${doc.summary}</div>
            </li>
        `).join('');
    }

    // ----------------------------------------------------
    // VIS-NETWORK GRAPH DRAWING
    // ----------------------------------------------------
    function renderGraph(ontology) {
        const container = document.getElementById('ontology-graph');
        
        if (!ontology.nodes || ontology.nodes.length === 0) {
            if (network) {
                network.destroy();
                network = null;
            }
            graphEmpty.classList.remove('hidden');
            return;
        }
        
        graphEmpty.classList.add('hidden');
        
        const visNodes = [];
        const visEdges = [];
        
        ontology.nodes.forEach(n => {
            const style = COLORS[n.type] || { background: '#1c1e24', border: '#9ca3af' };
            visNodes.push({
                id: n.id,
                label: n.name,
                shape: 'dot',
                size: n.type === 'Agreement' ? 22 : 16, // Visual hierarchy
                color: {
                    background: style.background,
                    border: style.border,
                    highlight: style.highlight
                },
                font: {
                    color: '#f5f4f0',
                    face: 'Plus Jakarta Sans',
                    size: 11,
                    strokeWidth: 2,
                    strokeColor: '#101114'
                },
                borderWidth: 1.5,
                shadow: false,
                title: `${n.type}: ${n.name}`
            });
        });
        
        ontology.links.forEach((l, idx) => {
            visEdges.push({
                id: `edge_${idx}`,
                from: l.source,
                to: l.target,
                label: l.type.replace(/_/g, ' '),
                font: {
                    color: '#62646d',
                    size: 9,
                    face: 'Plus Jakarta Sans',
                    strokeWidth: 0,
                    align: 'middle'
                },
                color: {
                    color: 'rgba(255, 255, 255, 0.12)',
                    highlight: 'var(--accent-bronze)',
                    hover: 'rgba(255, 255, 255, 0.25)'
                },
                arrows: {
                    to: { enabled: true, scaleFactor: 0.4 }
                },
                width: 1.2,
                smooth: {
                    type: 'curvedCW',
                    roundness: 0.12
                }
            });
        });
        
        const data = {
            nodes: new vis.DataSet(visNodes),
            edges: new vis.DataSet(visEdges)
        };
        
        const options = {
            physics: {
                enabled: physicsSwitch.checked,
                barnesHut: {
                    gravitationalConstant: -1800,
                    centralGravity: 0.35,
                    springLength: 110,
                    springConstant: 0.04,
                    damping: 0.09,
                    avoidOverlap: 0.25
                },
                solver: 'barnesHut'
            },
            interaction: {
                hover: true,
                tooltipDelay: 300,
                selectable: true,
                selectConnectedEdges: true
            }
        };
        
        network = new vis.Network(container, data, options);
        
        network.on("selectNode", (params) => {
            const selectedNodeId = params.nodes[0];
            const node = rawOntology.nodes.find(n => n.id === selectedNodeId);
            if (node) {
                showNodeDetails(node);
            }
        });
        
        network.on("selectEdge", (params) => {
            if (params.nodes.length > 0) return;
            const edgeId = params.edges[0];
            const edgeIndex = parseInt(edgeId.split('_')[1]);
            const link = rawOntology.links[edgeIndex];
            if (link) {
                showLinkDetails(link);
            }
        });
        
        network.on("deselectNode", () => clearDetails());
        network.on("deselectEdge", () => clearDetails());
    }

    physicsSwitch.addEventListener('change', () => {
        if (network) {
            network.setOptions({ physics: { enabled: physicsSwitch.checked } });
        }
    });

    zoomFitBtn.addEventListener('click', () => {
        if (network) {
            network.fit({ animation: true });
        }
    });

    function applySearchAndFilter() {
        if (!network) return;
        
        const search = searchInput.value.toLowerCase().trim();
        const type = filterType.value;
        
        const filteredNodes = rawOntology.nodes.filter(n => {
            const matchesSearch = n.name.toLowerCase().includes(search) || n.details.toLowerCase().includes(search);
            const matchesType = (type === 'ALL' || n.type === type);
            return matchesSearch && matchesType;
        });
        
        const filteredIds = new Set(filteredNodes.map(n => n.id));
        
        const updatedNodes = [];
        rawOntology.nodes.forEach(n => {
            const isVisible = filteredIds.has(n.id);
            updatedNodes.push({
                id: n.id,
                hidden: !isVisible,
                opacity: isVisible ? 1.0 : 0.1
            });
        });
        
        const updatedEdges = [];
        rawOntology.links.forEach((l, idx) => {
            const isVisible = filteredIds.has(l.source) && filteredIds.has(l.target);
            updatedEdges.push({
                id: `edge_${idx}`,
                hidden: !isVisible,
                opacity: isVisible ? 1.0 : 0.1
            });
        });
        
        network.body.data.nodes.update(updatedNodes);
        network.body.data.edges.update(updatedEdges);
    }
    
    searchInput.addEventListener('input', applySearchAndFilter);
    filterType.addEventListener('change', applySearchAndFilter);

    // ----------------------------------------------------
    // ONTOLOGY SELECTION DETAILS VIEW
    // ----------------------------------------------------
    function showNodeDetails(node) {
        tabBtns.forEach(b => b.classList.remove('active'));
        tabPanes.forEach(pane => pane.classList.remove('active'));
        tabBtns[1].classList.add('active');
        detailsContent.parentNode.classList.add('active');
        
        detailsEmpty.classList.add('hidden');
        detailsContent.classList.remove('hidden');
        
        detailsType.className = `details-badge ${node.type.toLowerCase()}`;
        detailsType.innerText = node.type;
        
        detailsName.innerText = node.name;
        detailsDesc.innerText = node.details || 'No documented records in files.';
        
        const connections = rawOntology.links.filter(l => l.source === node.id || l.target === node.id);
        if (connections.length === 0) {
            detailsConnections.innerHTML = '<li class="text-muted" style="font-size: 11px; font-style: italic;">No connections found.</li>';
        } else {
            detailsConnections.innerHTML = connections.map(conn => {
                const isSource = conn.source === node.id;
                const relatedId = isSource ? conn.target : conn.source;
                const relatedNode = rawOntology.nodes.find(n => n.id === relatedId);
                const relatedName = relatedNode ? relatedNode.name : relatedId;
                const directionText = isSource ? `➔ ${relatedName}` : `⇠ ${relatedName}`;
                
                return `
                    <li class="connection-item">
                        <div class="conn-header">
                            <span class="conn-label" data-node-id="${relatedId}">${directionText}</span>
                            <span class="conn-relation">${conn.type.replace(/_/g, ' ')}</span>
                        </div>
                        ${conn.evidence ? `<div class="conn-evidence">"${conn.evidence}"</div>` : ''}
                    </li>
                `;
            }).join('');
            
            detailsConnections.querySelectorAll('.conn-label').forEach(label => {
                label.addEventListener('click', () => {
                    const nodeId = label.getAttribute('data-node-id');
                    const targetNode = rawOntology.nodes.find(n => n.id === nodeId);
                    if (targetNode && network) {
                        network.selectNodes([nodeId]);
                        showNodeDetails(targetNode);
                        network.focus(nodeId, { animation: true });
                    }
                });
            });
        }
        
        const docs = node.documents || [];
        if (docs.length === 0) {
            detailsDocs.innerHTML = '<span class="text-muted" style="font-size: 11px;">No source documents.</span>';
        } else {
            detailsDocs.innerHTML = docs.map(d => `
                <span class="doc-badge"><i class="fa-solid fa-file-lines"></i> ${d}</span>
            `).join('');
        }
    }

    function showLinkDetails(link) {
        tabBtns.forEach(b => b.classList.remove('active'));
        tabPanes.forEach(pane => pane.classList.remove('active'));
        tabBtns[1].classList.add('active');
        detailsContent.parentNode.classList.add('active');
        
        detailsEmpty.classList.add('hidden');
        detailsContent.classList.remove('hidden');
        
        const srcNode = rawOntology.nodes.find(n => n.id === link.source);
        const tgtNode = rawOntology.nodes.find(n => n.id === link.target);
        
        detailsType.className = `details-badge`;
        detailsType.style.backgroundColor = 'rgba(197, 168, 128, 0.04)';
        detailsType.style.color = 'var(--accent-bronze)';
        detailsType.style.borderColor = 'rgba(197, 168, 128, 0.15)';
        detailsType.innerText = "Connection Details";
        
        detailsName.innerText = `${srcNode ? srcNode.name : link.source} ➔ ${tgtNode ? tgtNode.name : link.target}`;
        
        detailsDesc.innerHTML = `
            <strong>Relationship:</strong> ${link.type.replace(/_/g, ' ').toUpperCase()}<br>
            <strong>Probability:</strong> ${(link.confidence * 100).toFixed(0)}%
        `;
        
        detailsConnections.innerHTML = `
            <li class="connection-item">
                <div class="conn-header">
                    <span class="conn-relation" style="font-size: 9px;">CITATIVE CLAUSE EVIDENCE</span>
                </div>
                <div class="conn-evidence" style="font-size: 12px; margin-top: 10px; color: var(--text-primary);">
                    ${link.evidence ? `"${link.evidence}"` : 'No direct clause quote stored.'}
                </div>
            </li>
        `;
        
        const docs = link.documents || [];
        detailsDocs.innerHTML = docs.map(d => `
            <span class="doc-badge"><i class="fa-solid fa-file-lines"></i> ${d}</span>
        `).join('');
    }

    function clearDetails() {
        detailsEmpty.classList.remove('hidden');
        detailsContent.classList.add('hidden');
    }

    // ----------------------------------------------------
    // LAWYER CO-PILOT CHAT INTERFACE
    // ----------------------------------------------------
    async function submitChatQuery(queryText) {
        if (!queryText) return;
        
        appendMessage('user', queryText);
        chatInput.value = '';
        
        const typingEl = appendMessage('system', '<div class="spinner spinner-sm" style="display: inline-block; vertical-align: middle; margin-right: 8px;"></div> Analyzing case documents and connection pathways...');
        
        try {
            const res = await fetch(`${API_BASE}/api/query`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    query: queryText,
                    api_key: userApiKey
                })
            });
            
            const data = await res.json();
            typingEl.remove();
            
            if (res.status === 200) {
                const formatted = formatMarkdown(data.answer);
                appendMessage('system', formatted);
            } else {
                appendMessage('system', `<span class="text-danger"><i class="fa-solid fa-circle-exclamation"></i> Error compiling analysis: ${data.detail || "Server error"}</span>`);
            }
        } catch (e) {
            typingEl.remove();
            appendMessage('system', `<span class="text-danger"><i class="fa-solid fa-circle-exclamation"></i> Failed to communicate with engine: ${e.message}</span>`);
        }
    }

    sendQueryBtn.addEventListener('click', () => {
        const text = chatInput.value.trim();
        submitChatQuery(text);
    });

    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            const text = chatInput.value.trim();
            submitChatQuery(text);
        }
    });

    tagQueries.forEach(tag => {
        tag.addEventListener('click', () => {
            const queryText = tag.innerText;
            submitChatQuery(queryText);
        });
    });

    function appendMessage(sender, content) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `chat-message ${sender}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = content;
        
        msgDiv.appendChild(contentDiv);
        chatHistory.appendChild(msgDiv);
        
        chatHistory.scrollTop = chatHistory.scrollHeight;
        return msgDiv;
    }

    function formatMarkdown(text) {
        if (!text) return '';
        
        let escaped = text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");
            
        escaped = escaped.replace(/^\*\*(.*?)\*\*/gm, '<h3>$1</h3>');
        escaped = escaped.replace(/\n\*\*(.*?)\*\*/g, '<br><h3>$1</h3>');
        escaped = escaped.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        escaped = escaped.replace(/^\s*[-*]\s+(.*)$/gm, '<li>$1</li>');
        escaped = escaped.replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>');
        escaped = escaped.replace(/<\/ul>\s*<ul>/g, '');
        escaped = escaped.replace(/\n/g, '<br>');
        
        return escaped;
    }

    // ----------------------------------------------------
    // DATABASE RESET
    // ----------------------------------------------------
    clearDbBtn.addEventListener('click', async () => {
        const projName = formatProjectDisplayName(currentProject);
        if (!confirm(`Are you sure you want to clear the entire legal graph and all files for the case: '${projName}'? This cannot be undone.`)) {
            return;
        }
        
        try {
            const res = await fetch(`${API_BASE}/api/clear`, { method: 'POST' });
            const data = await res.json();
            if (data.status === 'success') {
                alert(`Database cleared for case: '${projName}'.`);
                clearDetails();
                fetchAndRenderOntology();
            } else {
                alert("Error: " + data.message);
            }
        } catch (e) {
            alert("Failed to reset case database: " + e.message);
        }
    });
});
