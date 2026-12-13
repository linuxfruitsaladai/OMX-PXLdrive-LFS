#include "LatticeFit.hpp"
#include "LatticeDrop.hpp"
#include <cassert>
#include <iostream>

using namespace Hyprdrive::Lattice;

int main() {
    Axis column, row;
    // Drop into the hole below the right-hand window.
    column.consider(1, 100, 80, 195);
    column.consider(2, 200, 80, 195);
    column.consider(3, 100, 80, 195);
    row.consider(1, 100, 80, 201);
    row.consider(2, 100, 80, 201);
    row.consider(3, 200, 80, 201);
    assert(column.anchor == 2 && row.anchor == 3);
    assert(column.edge(195)==0 && row.edge(201)==0);
    assert(column.edge(59)==-1 && column.edge(241)==1);
    assert(row.edge(59)==-1 && row.edge(241)==1);
    std::vector<CBox> windows;
    double x,y,w,h;
    while (std::cin >> x >> y >> w >> h)
        windows.push_back({x,y,w,h});
    if (windows.empty())
        windows = {{-1000,-600,990,580},{0,-600,990,580},{0,0,990,580},{2000,0,990,580},{-1000,600,990,580}};
    Bounds bounds, panned;
    for (auto box: windows) {
        assert(bounds.add(box));
        box.x += 4821;
        box.y -= 5001;
        assert(panned.add(box));
    }
    assert(!bounds.add({0,0,0,200}));
    for (auto area: std::vector<CBox>{{12,192,1512,640},{58,40,120,72},{-1900,254,1670,740}}) {
        std::vector<CBox> projected;
        for (auto box: windows) {
            auto tile = bounds.project(box,area,area.w<200?0:12);
            assert(tile.w>0 && tile.h>0);
            assert(tile.x>=area.x-0.001 && tile.y>=area.y-0.001);
            assert(tile.x+tile.w<=area.x+area.w+0.001 && tile.y+tile.h<=area.y+area.h+0.001);
            for (auto prior:projected) assert(prior.intersection(tile).empty());
            projected.push_back(tile);
            box.x+=4821;
            box.y-=5001;
            auto translated = panned.project(box,area,area.w<200?0:12);
            assert((translated.middle()-tile.middle()).size()<0.001);
        }
        for (size_t i=0;i<windows.size();++i)
            for (size_t j=0;j<i;++j) {
                auto a = windows[i].middle()-windows[j].middle();
                auto b = projected[i].middle()-projected[j].middle();
                assert(std::abs(a.x*b.y-a.y*b.x)<0.001);
                assert(a.x*b.x+a.y*b.y>0);
            }
    }
    std::cout<<windows.size()<<" windows, fit and relative positions OK\n";
}
