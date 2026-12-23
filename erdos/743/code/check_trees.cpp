// check_trees.cpp -- independent completeness check of data/trees_k.txt.
//
// Enumerates ALL labelled trees on k vertices via Pruefer codes, canonises
// each with a centre-rooted canonical string, and requires every resulting
// class to be present in trees_k.txt (and every listed tree to be realised).
//
// Build: g++ -O2 -std=c++17 -o check_trees check_trees.cpp
// Usage: check_trees K data/trees_K.txt
#include <bits/stdc++.h>
using namespace std;

static string canonical(const vector<vector<int>>& adj){
    int n = adj.size();
    // centre by leaf peeling
    vector<int> deg(n), alive(n, 1);
    for (int v = 0; v < n; v++) deg[v] = adj[v].size();
    int remain = n;
    while (remain > 2){
        vector<int> leaves;
        for (int v = 0; v < n; v++) if (alive[v] && deg[v] == 1) leaves.push_back(v);
        for (int v : leaves){ alive[v] = 0; remain--; }
        for (int v : leaves)
            for (int w : adj[v]) if (alive[w]) deg[w]--;
    }
    function<string(int,int)> rec = [&](int v, int p) -> string {
        vector<string> kids;
        for (int w : adj[v]) if (w != p) kids.push_back(rec(w, v));
        sort(kids.begin(), kids.end());
        string s = "(";
        for (auto& c : kids) s += c;
        return s + ")";
    };
    vector<string> parts;
    for (int v = 0; v < n; v++) if (alive[v]) parts.push_back(rec(v, -1));
    sort(parts.begin(), parts.end());
    string s;
    for (auto& p : parts) s += p + "|";
    return s;
}

int main(int argc, char** argv){
    int k = atoi(argv[1]);
    const char* path = argv[2];
    vector<string> listed;
    {
        ifstream in(path);
        string line;
        while (getline(in, line)){
            if (line.empty()) continue;
            stringstream ss(line);
            vector<pair<int,int>> edges;
            int u, v;
            while (ss >> u >> v) edges.push_back({u, v});
            vector<vector<int>> adj(k);
            for (auto& e : edges){ adj[e.first].push_back(e.second); adj[e.second].push_back(e.first); }
            listed.push_back(canonical(adj));
        }
    }
    sort(listed.begin(), listed.end());
    if (adjacent_find(listed.begin(), listed.end()) != listed.end()){
        printf("FAIL duplicate isomorphism class in %s\n", path);
        return 1;
    }
    unordered_map<string, int> idx;
    for (int i = 0; i < (int)listed.size(); i++) idx[listed[i]] = i;
    vector<char> hit(listed.size(), 0);

    // enumerate all Pruefer codes of length k-2 over k symbols
    long long total = 1;
    for (int i = 0; i < k - 2; i++) total *= k;
    vector<int> code(k - 2);
    for (long long c = 0; c < total; c++){
        long long x = c;
        for (int i = 0; i < k - 2; i++){ code[i] = x % k; x /= k; }
        // decode
        vector<int> d(k, 1);
        for (int v : code) d[v]++;
        vector<vector<int>> adj(k);
        for (int v : code){
            int leaf = -1;
            for (int u = 0; u < k; u++) if (d[u] == 1){ leaf = u; break; }
            adj[leaf].push_back(v);
            adj[v].push_back(leaf);
            d[leaf]--; d[v]--;
        }
        vector<int> rest;
        for (int u = 0; u < k; u++) if (d[u] == 1) rest.push_back(u);
        if (rest.size() == 2){ adj[rest[0]].push_back(rest[1]); adj[rest[1]].push_back(rest[0]); }
        string s = canonical(adj);
        auto it = idx.find(s);
        if (it == idx.end()){
            printf("FAIL: labelled tree (code %lld) has no listed class\n", c);
            return 1;
        }
        hit[it->second] = 1;
    }
    long long missing = 0;
    for (char h : hit) missing += (h == 0);
    if (missing){
        printf("FAIL: %lld listed classes never realised by a labelled tree\n", missing);
        return 1;
    }
    printf("PASS k=%d: %lld labelled trees cover exactly %zu listed classes\n", k, total, listed.size());
    return 0;
}
