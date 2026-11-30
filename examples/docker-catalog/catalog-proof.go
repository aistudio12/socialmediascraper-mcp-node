// Original MIT test-only check of the generated Docker catalog metadata.
package main

import (
    "fmt"
    "os"
    "github.com/docker/mcp-registry/pkg/catalog"
    "gopkg.in/yaml.v3"
)
func main() {
    data,err:=os.ReadFile(os.Args[1]);if err!=nil{panic(err)}
    var c catalog.TopLevel
    if err=yaml.Unmarshal(data,&c);err!=nil{panic(err)}
    if len(c.Registry)!=1||c.Registry[0].Name!="socialmediascraper-preview"{panic("wrong selected registry entry")}
    t:=c.Registry[0].Tile
    if t.Image!="ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862"{panic("image is not pinned runtime")}
    if !t.DisableNetwork{panic("network disable setting missing")}
    if len(t.Secrets)!=0||len(t.Volumes)!=0{panic("unexpected secret or volume")}
    if t.Title!="SocialMediaScraper Request Preview"{panic("wrong brand")}
    fmt.Printf("DOCKER_CATALOG_METADATA_OK image_pinned=true disableNetwork=true secrets=0 volumes=0 tools_metadata_count=%d\n",len(t.Tools))
}
