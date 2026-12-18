/* SPDX-License-Identifier: GPL-2.0 */
/* Isolated reproducer from the target kernel page-flags.h and mm.h.
 * Compile with cc and run on the host; this does not exercise kernel mmap. */
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#define VM_BUG_ON_PAGE(condition,page) assert(!(condition))
#define unlikely(x) (x)
#define PageCompound(p) 0
#define __page_mapcount(p) 0
#define atomic_read(p) (*(p))
struct page { union { int32_t _mapcount; uint32_t page_type; }; };
#define PAGE_TYPE_BASE	0xf0000000
/* Reserve		0x0000007f to catch underflows of page_mapcount */
#define PG_buddy	0x00000080
#define PG_balloon	0x00000100
#define PG_kmemcg	0x00000200
#define PG_table	0x00000400

#define PageType(page, flag)						\
	((page->page_type & (PAGE_TYPE_BASE | flag)) == PAGE_TYPE_BASE)

#define PAGE_TYPE_OPS(uname, lname)					\
static __always_inline int Page##uname(struct page *page)		\
{									\
	return PageType(page, PG_##lname);				\
}									\
static __always_inline void __SetPage##uname(struct page *page)		\
{									\
	VM_BUG_ON_PAGE(!PageType(page, 0), page);			\
	page->page_type &= ~PG_##lname;					\
}									\
static __always_inline void __ClearPage##uname(struct page *page)	\
{									\
	VM_BUG_ON_PAGE(!Page##uname(page), page);			\
	page->page_type |= PG_##lname;					\
}


PAGE_TYPE_OPS(Kmemcg, kmemcg)
static inline int page_mapcount(struct page *page)
{
	if (unlikely(PageCompound(page)))
		return __page_mapcount(page);
	return atomic_read(&page->_mapcount) + 1;
}

int main(void) {
 struct page charged={._mapcount=-1};
 __SetPageKmemcg(&charged);
 charged._mapcount+=3;
 assert(page_mapcount(&charged)==-509);
 for(int aliases=1;aliases<=8;aliases++) {
  struct page plain={._mapcount=-1};
  plain._mapcount+=aliases;
  assert(page_mapcount(&plain)==aliases);
  plain._mapcount+=aliases; /* fork clones the mappings */
  assert(page_mapcount(&plain)==2*aliases);
  plain._mapcount-=2*aliases;
  assert(page_mapcount(&plain)==0);
 }
 puts("Actual page-type/mapcount definitions reproduce -509 with kmemcg; ordinary pages survive alias/fork/unmap accounting.");
}
