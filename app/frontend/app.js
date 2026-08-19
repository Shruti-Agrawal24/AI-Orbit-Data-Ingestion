
// =====================================================
// AI ORBIT FRONTEND
// Connects directly to the FastAPI backend
// =====================================================

const API_BASE = "";

// Cached data
let allRecords = [];
let allRelationships = [];


// =====================================================
// INITIALIZE
// =====================================================

document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();
});


// =====================================================
// LOAD DASHBOARD DATA
// =====================================================

async function loadDashboard() {

    try {

        const [recordsResponse, relationshipsResponse] =
            await Promise.all([
                fetch(`${API_BASE}/records`),
                fetch(`${API_BASE}/relationships`)
            ]);

        if (!recordsResponse.ok) {
            throw new Error("Unable to load records");
        }

        if (!relationshipsResponse.ok) {
            throw new Error("Unable to load relationships");
        }

        const recordsData = await recordsResponse.json();
        const relationshipsData = await relationshipsResponse.json();

        allRecords = recordsData.records || [];
        allRelationships = relationshipsData.relationships || [];

        updateMetrics();
        renderDistribution();
        renderRecentEntities();
        renderEntities();
        renderRelationships();

    } catch (error) {

        console.error("Dashboard loading error:", error);

        showToast("Unable to connect to API");
    }
}


// =====================================================
// UPDATE METRICS
// =====================================================

function updateMetrics() {

    const totalEntities =
        document.getElementById("totalEntities");

    const totalRelationships =
        document.getElementById("totalRelationships");

    const entityTypes =
        document.getElementById("entityTypes");

    const validationErrors =
        document.getElementById("validationErrors");

    const relationshipCount =
        document.getElementById("relationshipCount");


    if (totalEntities) {
        totalEntities.textContent = allRecords.length;
    }

    if (totalRelationships) {
        totalRelationships.textContent =
            allRelationships.length;
    }


    const types = new Set(
        allRecords
            .map(record => record.entity_type)
            .filter(Boolean)
    );


    if (entityTypes) {
        entityTypes.textContent = types.size;
    }


    if (validationErrors) {
        validationErrors.textContent = "0";
    }


    if (relationshipCount) {
        relationshipCount.textContent =
            allRelationships.length;
    }
}


// =====================================================
// ENTITY DISTRIBUTION
// =====================================================

function renderDistribution() {

    const container =
        document.getElementById("distribution");

    if (!container) {
        return;
    }

    container.innerHTML = "";


    if (!allRecords.length) {

        container.innerHTML =
            "<p class='empty'>No records available.</p>";

        return;
    }


    const counts = {};


    allRecords.forEach(record => {

        const type =
            record.entity_type || "unknown";

        counts[type] =
            (counts[type] || 0) + 1;
    });


    const sortedTypes =
        Object.entries(counts)
            .sort((a, b) => b[1] - a[1]);


    const max =
        sortedTypes.length
            ? sortedTypes[0][1]
            : 1;


    sortedTypes.forEach(([type, count]) => {

        const percentage =
            Math.max(
                8,
                (count / max) * 100
            );


        const row =
            document.createElement("div");

        row.className =
            "distribution-row";


        row.innerHTML = `

            <div class="distribution-top">

                <span class="distribution-name">
                    ${escapeHTML(type)}
                </span>

                <span class="distribution-count">
                    ${count}
                </span>

            </div>

            <div class="distribution-bar">

                <div
                    class="distribution-fill"
                    style="width:${percentage}%">
                </div>

            </div>

        `;


        container.appendChild(row);
    });
}


// =====================================================
// RECENT ENTITIES
// =====================================================

function renderRecentEntities() {

    const container =
        document.getElementById("recentEntities");

    if (!container) {
        return;
    }

    container.innerHTML = "";


    const recent =
        allRecords
            .slice(-5)
            .reverse();


    if (!recent.length) {

        container.innerHTML =
            "<p class='empty'>No entities available.</p>";

        return;
    }


    recent.forEach(record => {

        const item =
            document.createElement("div");

        item.className =
            "recent-item";


        const name =
            record.name ||
            record.title ||
            "Unnamed Entity";


        const type =
            record.entity_type ||
            "unknown";


        item.innerHTML = `

            <div class="recent-icon">
                ◉
            </div>

            <div class="recent-info">

                <strong>
                    ${escapeHTML(name)}
                </strong>

                <span>
                    ${escapeHTML(type)}
                </span>

            </div>

            <span class="type-badge">
                ${escapeHTML(type)}
            </span>

        `;


        // Make recent entity clickable too
        item.style.cursor = "pointer";

        item.addEventListener("click", () => {
            openEntityDetails(record);
        });


        container.appendChild(item);
    });
}


// =====================================================
// ENTITY DIRECTORY
// =====================================================

function renderEntities(records = allRecords) {

    const container =
        document.getElementById("entityList");

    if (!container) {
        return;
    }

    container.innerHTML = "";


    if (!records.length) {

        container.innerHTML = `
            <div class="panel">
                No entities found.
            </div>
        `;

        return;
    }


    records.forEach(record => {

        const card =
            document.createElement("div");

        card.className =
            "entity-card";


        const name =
            record.name ||
            record.title ||
            "Unnamed Entity";


        const description =
            record.description ||
            "No description available.";


        const type =
            record.entity_type ||
            "unknown";


        card.innerHTML = `

            <div class="entity-card-top">

                <span class="entity-type">
                    ${escapeHTML(type)}
                </span>

            </div>


            <h3>
                ${escapeHTML(name)}
            </h3>


            <p>
                ${escapeHTML(
                    String(description).slice(0, 180)
                )}
            </p>


            <div class="entity-view">
                View details →
            </div>

        `;


        // Make entire card clickable
        card.style.cursor = "pointer";


        card.addEventListener("click", () => {

            openEntityDetails(record);

        });


        container.appendChild(card);
    });
}


// =====================================================
// GET REAL ENTITY URL
// =====================================================

function getEntityUrl(record) {

    if (!record) {
        return null;
    }


    // -------------------------------------------------
    // 1. MAIN URL
    // This is the most important one for our dataset.
    // Example:
    // https://github.com/unslothai/unsloth
    // -------------------------------------------------

    if (
        typeof record.url === "string" &&
        record.url.startsWith("http")
    ) {

        return record.url;
    }


    // -------------------------------------------------
    // 2. SOURCE URL
    // -------------------------------------------------

    if (
        record.source &&
        typeof record.source === "object" &&
        typeof record.source.url === "string" &&
        record.source.url.startsWith("http")
    ) {

        return record.source.url;
    }


    // -------------------------------------------------
    // 3. COMMON DIRECT URL FIELDS
    // -------------------------------------------------

    const directUrls = [

        record.link,
        record.source_url,
        record.external_url,
        record.video_url,
        record.web_url

    ];


    for (const url of directUrls) {

        if (
            typeof url === "string" &&
            url.startsWith("http")
        ) {

            return url;
        }
    }


    // -------------------------------------------------
    // 4. METADATA URL FIELDS
    // -------------------------------------------------

    if (
        record.metadata &&
        typeof record.metadata === "object"
    ) {

        const metadataUrls = [

            record.metadata.html_url,
            record.metadata.url,
            record.metadata.video_url,
            record.metadata.web_url,
            record.metadata.link,
            record.metadata.article_url,
            record.metadata.repo_url

        ];


        for (const url of metadataUrls) {

            if (
                typeof url === "string" &&
                url.startsWith("http")
            ) {

                return url;
            }
        }
    }


    return null;
}


// =====================================================
// GET REAL SOURCE NAME
// =====================================================

function getSourceName(record) {

    if (!record) {
        return "Unknown";
    }


    // -------------------------------------------------
    // SOURCE OBJECT
    // Example:
    // "source": {
    //     "name": "GitHub",
    //     "url": null
    // }
    // -------------------------------------------------

    if (
        record.source &&
        typeof record.source === "object" &&
        record.source.name
    ) {

        return record.source.name;
    }


    // -------------------------------------------------
    // SOURCE STRING
    // -------------------------------------------------

    if (
        typeof record.source === "string"
    ) {

        return record.source;
    }


    // -------------------------------------------------
    // DETECT SOURCE FROM REAL URL
    // -------------------------------------------------

    const url =
        getEntityUrl(record);


    if (url) {

        const lowerUrl =
            url.toLowerCase();


        if (
            lowerUrl.includes("github.com")
        ) {

            return "GitHub";
        }


        if (
            lowerUrl.includes("youtube.com") ||
            lowerUrl.includes("youtu.be")
        ) {

            return "YouTube";
        }


        if (
            lowerUrl.includes("arxiv.org")
        ) {

            return "arXiv";
        }


        if (
            lowerUrl.includes("huggingface.co")
        ) {

            return "Hugging Face";
        }


        if (
            lowerUrl.includes("techcrunch.com")
        ) {

            return "TechCrunch";
        }


        if (
            lowerUrl.includes("theverge.com")
        ) {

            return "The Verge";
        }


        if (
            lowerUrl.includes("venturebeat.com")
        ) {

            return "VentureBeat";
        }


        if (
            lowerUrl.includes("technologyreview.com")
        ) {

            return "MIT Technology Review";
        }


        if (
            lowerUrl.includes("arstechnica.com")
        ) {

            return "Ars Technica";
        }
    }


    return "Unknown";
}


// =====================================================
// ENTITY DETAILS MODAL
// =====================================================

function openEntityDetails(record) {

    // Remove existing modal
    const existingModal =
        document.getElementById("entityModal");


    if (existingModal) {
        existingModal.remove();
    }


    const name =
        record.name ||
        record.title ||
        "Unnamed Entity";


    const description =
        record.description ||
        "No description available.";


    const type =
        record.entity_type ||
        "unknown";


    const sourceName =
        getSourceName(record);


    const sourceUrl =
        getEntityUrl(record);


    const modal =
        document.createElement("div");


    modal.id =
        "entityModal";


    modal.className =
        "entity-modal";


    // -------------------------------------------------
    // BUILD METADATA
    // -------------------------------------------------

    let metadataHTML = "";


    if (
        record.metadata &&
        typeof record.metadata === "object"
    ) {

        const metadataEntries =
            Object.entries(record.metadata);


        if (metadataEntries.length) {

            metadataHTML = `

                <div class="detail-card">

                    <h4>Metadata</h4>

                    <div class="metadata-list">

                        ${metadataEntries
                            .map(([key, value]) => `

                                <div class="metadata-row">

                                    <strong>
                                        ${escapeHTML(key)}
                                    </strong>

                                    <span>
                                        ${escapeHTML(
                                            formatMetadataValue(value)
                                        )}
                                    </span>

                                </div>

                            `)
                            .join("")}

                    </div>

                </div>

            `;
        }
    }


    // -------------------------------------------------
    // SOURCE BUTTON
    // -------------------------------------------------

    let sourceHTML = "";


    if (sourceUrl) {

        sourceHTML = `

            <a
                href="${escapeHTML(sourceUrl)}"
                target="_blank"
                rel="noopener noreferrer"
                class="source-link"
            >
                Open Source ↗
            </a>

        `;

    } else {

        sourceHTML = `

            <span class="no-source">
                Source URL not available
            </span>

        `;
    }


    // -------------------------------------------------
    // FINAL MODAL
    // -------------------------------------------------

    modal.innerHTML = `

        <div class="entity-modal-content">


            <button
                class="entity-modal-close"
                id="closeEntityModal"
                type="button"
            >
                ×
            </button>


            <!-- ENTITY TYPE -->

            <span class="entity-type">

                ${escapeHTML(type)}

            </span>


            <!-- ENTITY NAME -->

            <h2>

                ${escapeHTML(name)}

            </h2>


            <!-- DESCRIPTION -->

            <p class="entity-description">

                ${escapeHTML(description)}

            </p>


            <!-- DETAILS -->

            <div class="entity-details">


                <!-- ID -->

                <div class="detail-card">

                    <h4>
                        ID
                    </h4>

                    <p>
                        ${escapeHTML(
                            record.id || "N/A"
                        )}
                    </p>

                </div>


                <!-- SOURCE -->

                <div class="detail-card">

                    <h4>
                        Source
                    </h4>

                    <p class="source-name">

                        ${escapeHTML(sourceName)}

                    </p>

                    ${sourceHTML}

                </div>


                <!-- ENTITY TYPE -->

                <div class="detail-card">

                    <h4>
                        Entity Type
                    </h4>

                    <p>

                        ${escapeHTML(type)}

                    </p>

                </div>


                <!-- URL -->

                ${
                    sourceUrl
                    ?

                    `

                    <div class="detail-card">

                        <h4>
                            URL
                        </h4>

                        <p class="entity-url">

                            ${escapeHTML(sourceUrl)}

                        </p>

                    </div>

                    `

                    :

                    ""
                }


                <!-- METADATA -->

                ${metadataHTML}


            </div>


            <!-- MAIN SOURCE BUTTON -->

            ${
                sourceUrl

                ?

                `

                <a
                    href="${escapeHTML(sourceUrl)}"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="open-source-button"
                >

                    Visit ${escapeHTML(sourceName)} ↗

                </a>

                `

                :

                ""

            }


        </div>

    `;


    document.body.appendChild(modal);


    // -------------------------------------------------
    // CLOSE BUTTON
    // -------------------------------------------------

    const closeButton =
        document.getElementById(
            "closeEntityModal"
        );


    if (closeButton) {

        closeButton.addEventListener(
            "click",
            () => {

                modal.remove();

            }
        );
    }


    // -------------------------------------------------
    // CLICK OUTSIDE MODAL
    // -------------------------------------------------

    modal.addEventListener(
        "click",
        event => {

            if (
                event.target === modal
            ) {

                modal.remove();

            }

        }
    );


    // -------------------------------------------------
    // ESCAPE KEY
    // -------------------------------------------------

    function closeWithEscape(event) {

        if (
            event.key === "Escape"
        ) {

            modal.remove();

            document.removeEventListener(
                "keydown",
                closeWithEscape
            );
        }
    }


    document.addEventListener(
        "keydown",
        closeWithEscape
    );
}


// =====================================================
// FORMAT METADATA
// =====================================================

function formatMetadataValue(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "N/A";
    }


    if (
        typeof value === "object"
    ) {

        return JSON.stringify(value);
    }


    return String(value);
}


// =====================================================
// SEARCH
// =====================================================

async function searchEntities() {

    const input =
        document.getElementById(
            "searchInput"
        );


    if (!input) {
        return;
    }


    const query =
        input.value.trim();


    // Empty search → show everything

    if (!query) {

        renderEntities(allRecords);

        return;
    }


    try {

        const response =
            await fetch(
                `${API_BASE}/search?q=${encodeURIComponent(query)}`
            );


        if (!response.ok) {

            throw new Error(
                "Search failed"
            );
        }


        const data =
            await response.json();


        renderEntities(
            data.records || []
        );


    } catch (error) {

        console.error(
            "Search error:",
            error
        );

        showToast(
            "Search failed"
        );
    }
}


// =====================================================
// ENTER KEY FOR SEARCH
// =====================================================

document.addEventListener(
    "keydown",
    event => {

        if (
            event.key === "Enter" &&
            document.activeElement?.id ===
            "searchInput"
        ) {

            searchEntities();
        }

    }
);


// =====================================================
// RELATIONSHIPS
// =====================================================

function renderRelationships() {

    const container =
        document.getElementById("relationshipList");

    container.innerHTML = "";

    if (!allRelationships.length) {

        container.innerHTML =
            "<p class='empty'>No relationships available.</p>";

        return;
    }


    // Create a quick ID → record lookup
    const recordMap = new Map();

    allRecords.forEach(record => {

        if (record.id) {
            recordMap.set(record.id, record);
        }

    });


    // SHOW ALL RELATIONSHIPS
    allRelationships.forEach(relation => {

        const item =
            document.createElement("div");

        item.className =
            "relationship-item";


        // ---------------------------------------------
        // Get source and target IDs
        // ---------------------------------------------

        const sourceId =
            relation.source_id ||
            relation.source ||
            relation.from ||
            null;


        const targetId =
            relation.target_id ||
            relation.target ||
            relation.to ||
            null;


        // ---------------------------------------------
        // Find actual entity records
        // ---------------------------------------------

        const sourceRecord =
            recordMap.get(sourceId);

        const targetRecord =
            recordMap.get(targetId);


        // ---------------------------------------------
        // Get entity names
        // ---------------------------------------------

        const sourceName =
            sourceRecord?.name ||
            sourceRecord?.title ||
            sourceId ||
            "Unknown";


        const targetName =
            targetRecord?.name ||
            targetRecord?.title ||
            targetId ||
            "Unknown";


        // ---------------------------------------------
        // Relationship type
        // ---------------------------------------------

        const relationType =
            relation.relationship_type ||
            relation.type ||
            "related_to";


        // ---------------------------------------------
        // Create HTML
        // ---------------------------------------------

        item.innerHTML = `

            <button
                class="relationship-entity relationship-source"
                type="button"
            >
                ${escapeHTML(String(sourceName))}
            </button>


            <span class="relationship-type">
                ${escapeHTML(String(relationType))}
            </span>


            <button
                class="relationship-entity relationship-target"
                type="button"
            >
                ${escapeHTML(String(targetName))}
            </button>

        `;


        // ---------------------------------------------
        // Make source clickable
        // ---------------------------------------------

        const sourceButton =
            item.querySelector(".relationship-source");


        if (sourceRecord) {

            sourceButton.addEventListener(
                "click",
                () => {
                    openEntityDetails(sourceRecord);
                }
            );

        } else {

            sourceButton.disabled = true;

        }


        // ---------------------------------------------
        // Make target clickable
        // ---------------------------------------------

        const targetButton =
            item.querySelector(".relationship-target");


        if (targetRecord) {

            targetButton.addEventListener(
                "click",
                () => {
                    openEntityDetails(targetRecord);
                }
            );

        } else {

            targetButton.disabled = true;

        }


        container.appendChild(item);

    });

}




// =====================================================
// NAVIGATION
// =====================================================

function showSection(
    sectionId,
    clickedButton = null
) {

    document
        .querySelectorAll(".section")
        .forEach(section => {

            section.classList.remove(
                "active-section"
            );

        });


    const section =
        document.getElementById(
            sectionId
        );


    if (section) {

        section.classList.add(
            "active-section"
        );
    }


    document
        .querySelectorAll(".nav-item")
        .forEach(button => {

            button.classList.remove(
                "active"
            );

        });


    if (clickedButton) {

        clickedButton.classList.add(
            "active"
        );

    } else {

        const matchingButton =
            [
                ...document.querySelectorAll(
                    ".nav-item"
                )
            ]
            .find(button =>
                button
                    .getAttribute("onclick")
                    ?.includes(
                        `'${sectionId}'`
                    )
            );


        if (matchingButton) {

            matchingButton.classList.add(
                "active"
            );
        }
    }
}


// =====================================================
// API DOCS
// =====================================================

function openDocs() {

    window.open(
        "/docs",
        "_blank"
    );
}


// =====================================================
// HEALTH CHECK
// =====================================================

async function checkHealth() {

    try {

        const response =
            await fetch("/health");


        if (!response.ok) {

            throw new Error(
                "Health check failed"
            );
        }


        const data =
            await response.json();


        if (
            data.status === "healthy"
        ) {

            showToast(
                "✓ API is healthy and running"
            );

        } else {

            showToast(
                "API responded but is not healthy"
            );
        }


    } catch (error) {

        console.error(
            "Health check error:",
            error
        );

        showToast(
            "✕ API health check failed"
        );
    }
}


// =====================================================
// TOAST
// =====================================================

function showToast(message) {

    const toast =
        document.getElementById(
            "toast"
        );


    if (!toast) {

        console.log(message);

        return;
    }


    toast.textContent =
        message;


    toast.classList.add(
        "show"
    );


    setTimeout(() => {

        toast.classList.remove(
            "show"
        );

    }, 3000);
}


// =====================================================
// SECURITY / HTML ESCAPING
// =====================================================

function escapeHTML(value) {

    return String(value)
        .replaceAll(
            "&",
            "&amp;"
        )
        .replaceAll(
            "<",
            "&lt;"
        )
        .replaceAll(
            ">",
            "&gt;"
        )
        .replaceAll(
            '"',
            "&quot;"
        )
        .replaceAll(
            "'",
            "&#039;"
        );
}